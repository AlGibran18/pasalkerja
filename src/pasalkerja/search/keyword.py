"""Keyword search with BM25."""

import re
from collections import Counter
from collections.abc import Sequence
from math import log

import numpy as np
from numpy.typing import NDArray

# The usual defaults. They were not tuned: 18 questions are too few for that.
K1 = 1.5
B = 0.75


def words(text: str) -> list[str]:
    return re.findall(r"[a-z]+|\d+", text.lower())


class KeywordIndex:
    def __init__(self, passages: Sequence[str]) -> None:
        self.counts = [Counter(words(passage)) for passage in passages]
        self.lengths = np.array([count.total() for count in self.counts], dtype=np.float64)
        self.containing = Counter(word for count in self.counts for word in count)

    def score(self, question: str) -> NDArray[np.float64]:
        """Return the BM25 score of every passage."""
        scores = np.zeros(len(self.counts))
        length_factor = K1 * (1 - B + B * self.lengths / self.lengths.mean())
        for word in words(question):
            found_in = self.containing[word]
            if found_in:
                rarity = log(1 + (len(self.counts) - found_in + 0.5) / (found_in + 0.5))
                counts = np.array([count[word] for count in self.counts])
                scores += rarity * counts * (K1 + 1) / (counts + length_factor)
        return scores
