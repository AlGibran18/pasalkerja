"""Cut records into passages short enough to compare with a question."""

import re
from collections.abc import Sequence
from dataclasses import dataclass

from pasalkerja.corpus.build import Record
from pasalkerja.corpus.rulings import load_rulings

LIMIT = 1000


@dataclass(frozen=True)
class Passage:
    record: int
    text: str
    since: str = ""  # the first day it applies, when later than its record


def pack(text: str) -> list[str]:
    """Join lines into parts of about LIMIT characters.

    A list keeps its opening line in every part, because an item means little without it.
    A line that is too long by itself is cut between sentences.
    """
    lines: list[str] = []
    for line in text.split("\n"):
        lines += re.split(r"(?<=\.) (?=[A-Z])", line) if len(line) > LIMIT * 1.2 else [line]
    first, *rest = lines
    opening = first if first.endswith(":") else ""
    parts, current = [], first
    for line in rest:
        if len(current) + len(line) > LIMIT:
            parts.append(current)
            current = opening
        current = f"{current}\n{line}".strip()
    return [*parts, current]


def build_passages(records: Sequence[Record]) -> list[Passage]:
    """Return the passages of the law and its elucidation, each under its chapter title."""
    passages = []
    for number, record in enumerate(records):
        parts = pack(record.text)
        if record.elucidation.lower().rstrip(".") != "cukup jelas":
            parts += pack(record.elucidation)
        passages += [Passage(number, f"{record.chapter_title}\n{part}") for part in parts if part]
        if ruling := load_rulings().get(record.id):
            text = f"{record.chapter_title}\n{ruling.meaning}"
            passages.append(Passage(number, text, ruling.effective_from))
    return passages
