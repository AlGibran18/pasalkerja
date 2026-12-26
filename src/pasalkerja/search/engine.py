"""Rank the articles that were in force on a given day."""

from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property

import numpy as np
from numpy.typing import NDArray

from pasalkerja.corpus.build import Record, load_records
from pasalkerja.corpus.rulings import load_rulings
from pasalkerja.search.keyword import KeywordIndex
from pasalkerja.search.passages import build_passages
from pasalkerja.search.semantic import SemanticIndex
from pasalkerja.sources import load_sources

METHODS = ("keyword", "semantic", "combined")
DEFAULT_METHOD = "semantic"  # docs/SEARCH.md has the numbers behind this choice
RRF_K = 60
NEW_LAW_FROM = "2026-10-28"  # Law 27/2026, Article 313


@dataclass(frozen=True)
class Hit:
    record: Record
    score: float
    notes: list[str]


def in_force(record: Record, day: str | None) -> bool:
    return day is None or record.effective_from <= day <= (record.effective_to or "9999")


def notes_on(record: Record, day: str | None) -> list[str]:
    """Return what a reader must know to use this record on that day."""
    notes: list[str] = []
    if day is None:
        return notes
    if record.status == "conditional" and record.status_note and day >= NEW_LAW_FROM:
        notes.append(record.status_note)
    if record.regulation == "UU 13/2003":
        notes.append("Putusan MK atas UU 13/2003 sebelum tahun 2020 belum dimuat di sini.")
    ruling = load_rulings().get(record.id)
    if ruling and day >= ruling.effective_from:
        notes.append(
            f"{ruling.name} (amar {ruling.clause}, halaman {ruling.page}): {ruling.meaning}"
        )
    return notes


def fuse(*scores: NDArray[np.float64]) -> NDArray[np.float64]:
    """Combine rankings with Reciprocal Rank Fusion, which ignores the size of the scores."""
    fused = np.zeros(len(scores[0]))
    for values in scores:
        order = np.argsort(-values, kind="stable")
        fused[order] += 1 / (RRF_K + 1 + np.arange(len(values)))
    return fused


class SearchEngine:
    def __init__(self, records: Sequence[Record] | None = None) -> None:
        if records is None:
            records = [r for source in load_sources() for r in load_records(source.id)]
        self.records = records
        self.passages = build_passages(records)
        self.owners = np.array([passage.record for passage in self.passages])

    @cached_property
    def keyword(self) -> KeywordIndex:
        return KeywordIndex([passage.text for passage in self.passages])

    @cached_property
    def semantic(self) -> SemanticIndex:
        return SemanticIndex([passage.text for passage in self.passages])

    def best_per_record(self, scores: NDArray[np.float64], day: str | None) -> NDArray[np.float64]:
        """Give every record the score of its best passage among those that apply on that day."""
        best = np.full(len(self.records), -np.inf)
        applies = np.array(
            [
                in_force(self.records[passage.record], day) and passage.since <= (day or "9999")
                for passage in self.passages
            ]
        )
        np.maximum.at(best, self.owners[applies], scores[applies])
        return best

    def score(self, question: str, day: str | None, method: str) -> NDArray[np.float64]:
        if method == "keyword":
            return self.best_per_record(self.keyword.score(question), day)
        if method == "semantic":
            return self.best_per_record(self.semantic.score(question), day)
        if method == "combined":
            keyword, semantic = (self.score(question, day, name) for name in METHODS[:2])
            return np.where(np.isinf(semantic), -np.inf, fuse(keyword, semantic))
        raise ValueError(f"unknown search method: {method}")

    def search(
        self, question: str, day: str | None, method: str = DEFAULT_METHOD, top: int = 5
    ) -> list[Hit]:
        """Return the best articles in force on a day (YYYY-MM-DD), each with its best paragraph.

        Without a day, every version of every law is searched. Only the comparison uses that.
        """
        return self.rank(self.score(question, day, method), day, top)

    def search_all(self, questions: Sequence[str], day: str, top: int = 5) -> list[Hit]:
        """Search for several wordings of one question, and rank by their average similarity."""
        scores = [self.score(question, day, "semantic") for question in questions]
        return self.rank(np.mean(scores, axis=0), day, top)

    def rank(self, scores: NDArray[np.float64], day: str | None, top: int) -> list[Hit]:
        hits: dict[tuple[str, str], Hit] = {}
        for index in np.argsort(-scores, kind="stable"):
            if np.isinf(scores[index]) or len(hits) == top:
                break
            record = self.records[index]
            hit = Hit(record, float(scores[index]), notes_on(record, day))
            hits.setdefault((record.regulation, record.article), hit)
        return list(hits.values())
