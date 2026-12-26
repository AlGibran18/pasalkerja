"""Rank articles with one of three methods."""

from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property

import numpy as np
from numpy.typing import NDArray

from pasalkerja.corpus.build import Record, load_records
from pasalkerja.search.keyword import KeywordIndex
from pasalkerja.search.passages import build_passages
from pasalkerja.search.semantic import SemanticIndex
from pasalkerja.sources import load_sources

METHODS = ("keyword", "semantic", "combined")
DEFAULT_METHOD = "semantic"  # docs/SEARCH.md has the numbers behind this choice
RRF_K = 60


@dataclass(frozen=True)
class Hit:
    record: Record
    score: float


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

    def best_per_record(self, scores: NDArray[np.float64]) -> NDArray[np.float64]:
        """Give every record the score of its best passage."""
        best = np.full(len(self.records), -np.inf)
        np.maximum.at(best, self.owners, scores)
        return best

    def score(self, question: str, method: str) -> NDArray[np.float64]:
        if method == "keyword":
            return self.best_per_record(self.keyword.score(question))
        if method == "semantic":
            return self.best_per_record(self.semantic.score(question))
        if method == "combined":
            return fuse(self.score(question, "keyword"), self.score(question, "semantic"))
        raise ValueError(f"unknown search method: {method}")

    def search(self, question: str, method: str = DEFAULT_METHOD, top: int = 5) -> list[Hit]:
        """Return the best articles, each with its best paragraph."""
        scores = self.score(question, method)
        hits: dict[tuple[str, int], Hit] = {}
        for index in np.argsort(-scores, kind="stable"):
            record = self.records[index]
            hits.setdefault((record.regulation, record.article), Hit(record, float(scores[index])))
            if len(hits) == top:
                break
        return list(hits.values())
