"""Read an article that amends another law item by item.

Article 81 of the Job Creation laws lists its changes to Law 13/2003 as numbered items: change an
article, delete one, or insert new ones. The item numbers are checked to run 1, 2, 3 without a gap.
"""

import re
from dataclasses import dataclass

from pasalkerja.corpus.clean import AMENDMENT, Line
from pasalkerja.corpus.split import (
    ELUCIDATION_PARAGRAPH,
    PARAGRAPH,
    Article,
    StructureError,
    split_articles,
)

ITEM_END = re.compile(r"(?:berikut:|dihapus\.)$")
MAX_ITEM_LINES = 6


@dataclass(frozen=True)
class Item:
    number: int
    deleted: bool
    articles: list[str]


def read_items(lines: list[Line]) -> tuple[list[Item], list[Line]]:
    """Return the items, and the text of the articles they introduce."""
    items: list[Item] = []
    rest: list[Line] = []
    index = 1  # the first line is the heading of the amending article
    while index < len(lines):
        line = lines[index]
        match = AMENDMENT.match(line.text)
        if match and int(match[1]) == len(items) + 1:
            text = line.text
            for _ in range(MAX_ITEM_LINES):
                if ITEM_END.search(text):
                    break
                index += 1
                text += " " + lines[index].text
            else:
                raise StructureError(f"page {line.page}: item {match[1]} has no end")
            named = re.findall(r"Pasal ?(\d+[A-Z]?)", text)
            if match[2].startswith("Di"):
                named = named[2:]  # the first two only say where the new articles go
            elif match[2] == "Judul":
                named = []
            items.append(Item(int(match[1]), text.endswith("dihapus."), named))
        elif items and items[-1].articles and not items[-1].deleted:
            rest.append(line)
        index += 1
    return items, rest


def read_elucidations(lines: list[Line], items: list[Item]) -> list[Line]:
    """Return the elucidation without the item labels and the items that hold no text."""
    rest: list[Line] = []
    number = 0
    for line in lines[1:]:
        if number < len(items) and line.text == f"Angka {number + 1}":
            following = items[number].articles
            position = lines.index(line)
            heading = lines[position + 1].text
            if not following or heading.replace(" ", "") == f"Pasal{following[0]}":
                number += 1
                continue
        if number and items[number - 1].articles and not items[number - 1].deleted:
            rest.append(line)
    if number != len(items):
        raise StructureError(f"the elucidation covers {number} of {len(items)} items")
    return rest


def section(lines: list[Line], article: int, start: int = 0) -> tuple[int, int]:
    """Return where the text of an article starts and ends."""
    texts = [line.text for line in lines]
    first = texts.index(f"Pasal {article}", start)
    last = next(
        (i for i in range(first, len(texts)) if texts[i] == f"Pasal {article + 1}"), len(texts)
    )
    return first, last


def split_amendments(
    lines: list[Line], amending_article: int
) -> tuple[list[Item], list[Article], list[Article]]:
    """Return the items, the new text of the amended articles, and their elucidation."""
    first, last = section(lines, amending_article)
    items, body = read_items(lines[first:last])
    first, last = section(lines, amending_article, last)
    elucidation = read_elucidations(lines[first:last], items)
    numbers = [number for item in items if not item.deleted for number in item.articles]
    return (
        items,
        split_articles(body, PARAGRAPH, numbers),
        split_articles(elucidation, ELUCIDATION_PARAGRAPH, numbers),
    )
