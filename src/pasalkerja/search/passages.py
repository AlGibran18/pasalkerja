"""Cut records into passages short enough to compare with a question."""

from collections.abc import Sequence
from dataclasses import dataclass

from pasalkerja.corpus.build import Record

LIMIT = 1000


@dataclass(frozen=True)
class Passage:
    record: int
    text: str


def pack(text: str) -> list[str]:
    """Join lines into parts of about LIMIT characters.

    A list keeps its opening line in every part, because an item means little without it.
    """
    first, *rest = text.split("\n")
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
        if record.elucidation.lower() != "cukup jelas.":
            parts += pack(record.elucidation)
        passages += [Passage(number, f"{record.chapter_title}\n{part}") for part in parts if part]
    return passages
