"""Split a cleaned law into articles and paragraphs, and attach the elucidation of each.

The numbering is checked while reading: articles and paragraphs must run 1, 2, 3 without a gap.
A document that breaks this order stops the build instead of giving a wrong record.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from string import ascii_uppercase

from pasalkerja.corpus.clean import Line

ARTICLE = re.compile(r"Pasal ?(\d+[A-Z]?)")
CHAPTER = re.compile(r"BAB ([IVXL]+)")
SECTION = re.compile(r"(?:Bagian|Paragraf) [A-Z\d]\w*(?: \w+)?")
PARAGRAPH = re.compile(r"\((\d+)\) (?=\S)")
ELUCIDATION_PARAGRAPH = re.compile(r"Ayat \((\d+)\)")
ITEM = re.compile(r"(?:[a-z]{1,2}|\d{1,2})\. ")
LABEL = re.compile(r"(?:Huruf [a-z]{1,2}|Angka \d+)")
# Set in data/corrections.json where a sentence closes a whole list, not only its last item.
CLOSING_MARK = "¶ "
SENTENCE_END = re.compile(r"[.;:](?: (?:dan|atau|dan/atau))?$|^(?:dan|atau|dan/atau)$")


class StructureError(ValueError):
    pass


@dataclass
class Unit:
    """One paragraph of an article, or the whole article when number is None."""

    number: int | None
    page: int
    lines: list[str] = field(default_factory=list)


@dataclass
class Article:
    number: str
    page: int
    chapter: str = ""
    chapter_title: str = ""
    units: list[Unit] = field(default_factory=list)


def join_lines(lines: list[str]) -> str:
    """Join printed lines, giving each list item its own line.

    A hyphen at the end of a line always belongs to a compound such as "perundang-undangan",
    because these documents do not break words. The same goes for the slash in "pekerja/buruh".
    """
    text = ""
    for line in lines:
        if not text:
            text = line
        elif LABEL.fullmatch(line) or (ITEM.match(line) and SENTENCE_END.search(text)):
            text += "\n" + line
        elif line.startswith(CLOSING_MARK):
            text += "\n" + line.removeprefix(CLOSING_MARK)
        elif text.endswith(("-", "/")):
            text += line
        else:
            text += " " + line
    return text


def split_articles(
    lines: list[Line], paragraph: re.Pattern[str], numbers: Sequence[str] | None = None
) -> list[Article]:
    """Split lines into articles, which must be numbered 1, 2, 3 or else as given in numbers."""
    articles: list[Article] = []
    chapter = ""
    title: list[str] = []
    in_heading = True
    previous = ""
    for index, line in enumerate(lines):
        text = line.text
        starts_block = in_heading or bool(SENTENCE_END.search(previous))
        if not starts_block and index + 1 < len(lines) and (match := ARTICLE.fullmatch(text)):
            # An article that lost its final dot still ends where the next number starts.
            following = str(len(articles) + 1) if numbers is None else ""
            starts_block = (
                match[1] == following and lines[index + 1].text[0] in "(" + ascii_uppercase
            )
        if starts_block and (match := CHAPTER.fullmatch(text)):
            chapter, title, in_heading = match[1], [], True
        elif starts_block and (match := ARTICLE.fullmatch(text)):
            count = len(articles)
            expected = str(count + 1) if numbers is None else [*numbers, "no more"][count]
            if match[1] != expected:
                raise StructureError(f"page {line.page}: Pasal {match[1]}, expected {expected}")
            articles.append(Article(match[1], line.page, chapter, " ".join(title)))
            in_heading = False
        elif starts_block and SECTION.fullmatch(text):
            in_heading = True
        elif in_heading:
            if text.isupper():
                title.append(text)
        else:
            units = articles[-1].units
            match = paragraph.match(text)
            if match and not (starts_block or not units):
                # A paragraph that lost its final dot still ends where the next number starts.
                follows = units[-1].number is not None and int(match[1]) == units[-1].number + 1
                if not follows or re.search(r"(?:\bayat|\bdan|\batau|,)$", previous):
                    match = None
            if match:
                number = int(match[1])
                last = units[-1].number if units else 0
                if last is None or number != last + 1:
                    raise StructureError(
                        f"page {line.page}: Pasal {articles[-1].number} ayat {number} after {last}"
                    )
                units.append(Unit(number, line.page))
                text = text[match.end() :]
            elif not units:
                units.append(Unit(None, line.page))
            if text:
                units[-1].lines.append(text)
        previous = line.text
    if numbers is not None and len(articles) != len(numbers):
        raise StructureError(f"{len(articles)} articles, expected {len(numbers)}")
    return articles


def split_document(lines: list[Line]) -> tuple[list[Article], list[Article]]:
    """Return the articles of the body and those of the elucidation."""
    texts = [line.text for line in lines]
    body_start = texts.index("BAB I")
    body_end = next(i for i, text in enumerate(texts) if text.startswith("Agar setiap orang"))
    elucidation_start = next(i for i, text in enumerate(texts) if "PASAL DEMI PASAL" in text) + 1
    elucidation_end = next(
        i for i, text in enumerate(texts) if text.startswith("TAMBAHAN LEMBARAN NEGARA REPUBLIK")
    )
    body = split_articles(lines[body_start:body_end], PARAGRAPH)
    elucidation = split_articles(lines[elucidation_start:elucidation_end], ELUCIDATION_PARAGRAPH)
    if len(body) != len(elucidation):
        raise StructureError(f"{len(body)} articles but {len(elucidation)} elucidations")
    return body, elucidation
