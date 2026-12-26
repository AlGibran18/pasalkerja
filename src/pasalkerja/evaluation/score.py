"""Score the output of a system against a question set.

uv run python -m pasalkerja.evaluation.score results.jsonl

Each line of the results file holds one question:

{"id": "dev-001", "retrieved": ["uu-27-2026/pasal-86/ayat-1"], "cited": [], "refused": false}
"""

import argparse
import json
from collections.abc import Sequence
from dataclasses import dataclass
from math import sqrt
from pathlib import Path

from pasalkerja.evaluation.questions import (
    KINDS,
    Question,
    article_of,
    check_lock,
    load_questions,
)

TOP = 5


@dataclass(frozen=True)
class Result:
    """What a system returned for one question. `retrieved` is ordered, best first."""

    id: str
    retrieved: list[str]
    cited: list[str]
    refused: bool


@dataclass(frozen=True)
class Rate:
    hits: int
    total: int

    @property
    def interval(self) -> tuple[float, float]:
        """Return the Wilson 95% confidence interval."""
        if not self.total:
            return 0.0, 1.0
        z, n = 1.959964, self.total
        p = self.hits / n
        center = p + z * z / (2 * n)
        margin = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
        scale = 1 + z * z / n
        return max(0.0, (center - margin) / scale), min(1.0, (center + margin) / scale)

    def __str__(self) -> str:
        if not self.total:
            return "no data"
        low, high = self.interval
        share = self.hits / self.total
        return f"{share:.0%} ({self.hits}/{self.total}, 95% interval {low:.0%} to {high:.0%})"


def found_all(question: Question, retrieved: Sequence[str]) -> bool:
    """Tell whether the first five results hold every article the answer needs."""
    articles = {article_of(record) for record in retrieved[:TOP]}
    return all(articles & {article_of(record) for record in group} for group in question.sources)


def score(questions: Sequence[Question], results: Sequence[Result]) -> dict[str, Rate]:
    """Return the four measures of the plan."""
    by_id = {result.id: result for result in results}
    if len(by_id) != len(results) or by_id.keys() != {question.id for question in questions}:
        raise ValueError("the results must hold every question exactly once")
    pairs = [(question, by_id[question.id]) for question in questions]
    valid = [(question, result) for question, result in pairs if not question.is_trap]
    traps = [result for question, result in pairs if question.is_trap]
    citations = [
        article_of(cited) in {article_of(record) for group in question.sources for record in group}
        for question, result in pairs
        if not result.refused
        for cited in result.cited
    ]
    return {
        "Recall@5": Rate(sum(found_all(q, r.retrieved) for q, r in valid), len(valid)),
        "Citation precision": Rate(sum(citations), len(citations)),
        "Correct refusals": Rate(sum(result.refused for result in traps), len(traps)),
        "Wrong refusals": Rate(sum(result.refused for _, result in valid), len(valid)),
    }


def report(questions: Sequence[Question], results: Sequence[Result]) -> str:
    lines = [f"{name}: {rate}" for name, rate in score(questions, results).items()]
    by_id = {result.id: result for result in results}
    lines += ["", "Recall@5 by kind"]
    for kind, label in KINDS.items():
        group = [question for question in questions if question.kind == kind]
        if kind != "trap":
            found = sum(found_all(question, by_id[question.id].retrieved) for question in group)
            lines.append(f"{label}: {Rate(found, len(group))}")
    failed = [
        question.id
        for question in questions
        if (
            not by_id[question.id].refused
            if question.is_trap
            else not found_all(question, by_id[question.id].retrieved)
        )
    ]
    lines += ["", "Failed: " + (", ".join(failed) or "none")]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Score results against a question set.")
    parser.add_argument("results", type=Path)
    parser.add_argument(
        "--locked", action="store_true", help="use the locked questions; only once, in stage 8"
    )
    options = parser.parse_args()
    if options.locked:
        check_lock()
    text = options.results.read_text(encoding="utf-8")
    # A results file may hold more, such as the wording of the answer.
    results = [
        Result(row["id"], row["retrieved"], row["cited"], row["refused"])
        for row in map(json.loads, text.splitlines())
    ]
    print(report(load_questions("locked" if options.locked else "dev"), results))


if __name__ == "__main__":
    main()
