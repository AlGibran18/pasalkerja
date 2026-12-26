"""The pages of the official PDFs as pictures, and where a quote stands on them.

The text under a scan is misread in places, so quotes are matched word by word with room for
mistakes. A quote that cannot be placed gets no mark, never a guess.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from threading import Lock
from typing import NamedTuple

import pypdfium2
from pypdfium2 import raw

from pasalkerja.corpus.build import Record
from pasalkerja.sources import RAW_DIR, Source, load_sources, verified_pdf

DOTS_PER_INCH = 150
SPAN = 7  # pages; the longest article, with the definitions, takes this many
SURE = 0.6  # share of the words that must be found
CLOSE = 0.9  # how much the letters of a marked quote must look like the quote
SLACK = 60  # words of header and footer that can stand between two parts of a paragraph

PDFIUM = Lock()  # PDFium can do only one thing at a time


class Word(NamedTuple):
    text: str
    page: int
    left: float  # the box, in percent of the page
    top: float
    right: float
    bottom: float


class Box(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float


@dataclass(frozen=True)
class Mark:
    page: int
    boxes: list[Box]


def plain_words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def align(wanted: Sequence[str], words: Sequence[Word]) -> list[Word]:
    """Return the words that hold the wanted text, or nothing when too few of them match."""
    if not wanted:
        return []
    texts = [word.text for word in words]
    anchor = SequenceMatcher(None, wanted, texts, autojunk=False).find_longest_match()
    start = max(0, anchor.b - anchor.a - SLACK)
    end = anchor.b + len(wanted) - anchor.a + SLACK
    matcher = SequenceMatcher(None, wanted, texts[start:end], autojunk=False)
    blocks = [block for block in matcher.get_matching_blocks() if block.size]
    if sum(block.size for block in blocks) < SURE * len(wanted):
        return []
    found: list[int] = []
    place = 0  # in the wanted text
    for block in blocks:
        missing, first = block.a - place, start + block.b
        previous = found[-1] + 1 if found else max(0, first - missing)
        # Misread words between two parts belong to the quote. A page header does not.
        if first - previous <= missing + 1:
            found.extend(range(previous, first))
        found.extend(range(first, first + block.size))
        place = block.a + block.size
    last = min(len(words), found[-1] + 1 + len(wanted) - place)
    found.extend(range(found[-1] + 1, last))
    return [words[index] for index in found]


def similar(wanted: Sequence[str], found: Sequence[Word]) -> float:
    texts = "".join(word.text for word in found)
    return SequenceMatcher(None, "".join(wanted), texts, autojunk=False).ratio()


def lines_of(words: Sequence[Word]) -> list[Mark]:
    """Join words into one box per line, page by page."""
    pages: dict[int, list[Box]] = {}
    for word in words:
        boxes = pages.setdefault(word.page, [])
        box = Box(*word[2:])
        if boxes:
            line = boxes[-1]
            middle = (box.top + box.bottom) / 2
            if line.top < middle < line.bottom and box.left >= line.left:
                boxes[-1] = Box(
                    line.left,
                    min(line.top, box.top),
                    max(line.right, box.right),
                    max(line.bottom, box.bottom),
                )
                continue
        boxes.append(box)
    return [
        Mark(page, [Box(*(round(side, 2) for side in box)) for box in boxes])
        for page, boxes in pages.items()
    ]


class Scans:
    def __init__(self, raw_dir: Path = RAW_DIR) -> None:
        self.raw_dir = raw_dir
        sources = load_sources(raw_dir)
        self.urls = {source.regulation: source.url for source in sources}
        self.sources: dict[str, Source] = {
            source.id: source for source in sources if (raw_dir / source.file).exists()
        }
        self.documents: dict[str, pypdfium2.PdfDocument] = {}
        self.words = lru_cache(maxsize=256)(self.read_words)
        self.image = lru_cache(maxsize=128)(self.draw)

    def document(self, source_id: str) -> pypdfium2.PdfDocument:
        if source_id not in self.documents:
            content = verified_pdf(self.sources[source_id], self.raw_dir)
            self.documents[source_id] = pypdfium2.PdfDocument(content)
        return self.documents[source_id]

    def has(self, source_id: str, page: int) -> bool:
        source = self.sources.get(source_id)
        return source is not None and 1 <= page <= source.pages

    def read_words(self, source_id: str, number: int) -> list[Word]:
        if not self.has(source_id, number):
            return []
        with PDFIUM:
            page = self.document(source_id)[number - 1]
            left, bottom, right, top = page.get_bbox()
            content = page.get_textpage()
            count = content.count_chars()
            text = "".join(chr(raw.FPDFText_GetUnicode(content, i)) for i in range(count)).lower()
            words = []
            for match in re.finditer(r"\w+", text):
                boxes = [content.get_charbox(i) for i in range(*match.span())]
                words.append(
                    Word(
                        match.group(),
                        number,
                        100 * (min(box[0] for box in boxes) - left) / (right - left),
                        100 * (top - max(box[3] for box in boxes)) / (top - bottom),
                        100 * (max(box[2] for box in boxes) - left) / (right - left),
                        100 * (top - min(box[1] for box in boxes)) / (top - bottom),
                    )
                )
            return words

    def draw(self, source_id: str, number: int) -> bytes:
        """Return the page as a WebP picture."""
        with PDFIUM:
            page = self.document(source_id)[number - 1]
            picture = page.render(scale=DOTS_PER_INCH / 72, grayscale=True).to_pil()
        output = BytesIO()
        picture.save(output, "WEBP", quality=55)
        return output.getvalue()

    def find(self, record: Record, quote: str) -> list[Mark]:
        """Return the lines of the quote on the pages of its paragraph."""
        source_id = record.id.split("/")[0]
        wanted = plain_words(quote)
        for text, first in (
            (record.text, record.source_page),
            (record.elucidation, record.elucidation_page),
        ):
            source = plain_words(text)
            if f" {' '.join(wanted)} " not in f" {' '.join(source)} ":
                continue
            words = [
                word
                for number in range(first, first + SPAN)
                for word in self.words(source_id, number)
            ]
            # First the paragraph, then the quote in it: the same words can stand elsewhere too.
            found = align(wanted, align(source, words))
            return lines_of(found) if similar(wanted, found) >= CLOSE else []
        return []
