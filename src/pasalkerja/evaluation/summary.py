"""Collect the saved results for the evaluation page, so no number on it is typed by hand.

uv run python -m pasalkerja.evaluation.summary

It reads only the files in eval/ and asks no model. A test keeps the page in step with them.
"""

import json
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from statistics import median
from typing import Any

from pasalkerja.evaluation.questions import (
    EVAL_DIR,
    KINDS,
    TRAP_REASONS,
    Question,
    article_of,
    check_lock,
    load_questions,
)
from pasalkerja.evaluation.score import TOP, Rate, Result, found_all, score
from pasalkerja.search.compare import TESTED, TODAY
from pasalkerja.sources import load_sources

RESULTS = EVAL_DIR / "results"
PAGE_DATA = EVAL_DIR.parent / "web" / "src" / "evaluation.json"
FINAL = "final-answers.jsonl"  # the locked questions, asked once
REVIEW = "final-review.json"  # what reading the answers against the key found
DEVELOPMENT = "answers.jsonl"  # the weaker of the two runs
VERDICTS = ("incomplete", "wrong", "refused")  # for questions that have an answer
# From section 5 of docs/PLAN.md. The last one is an upper limit.
TARGETS = {
    "Recall@5": 0.85,
    "Citation precision": 0.9,
    "Correct refusals": 0.8,
    "Wrong refusals": 0.1,
}


def read_run(name: str) -> dict[str, dict[str, Any]]:
    lines = (RESULTS / name).read_text(encoding="utf-8").splitlines()
    return {row["id"]: row for row in map(json.loads, lines)}


def rate(value: Rate) -> dict[str, float]:
    low, high = value.interval
    return {"hits": value.hits, "total": value.total, "low": round(low, 4), "high": round(high, 4)}


def problems(question: Question, row: dict[str, Any]) -> dict[str, Any]:
    """Say what went wrong, by the same rules as the four measures."""
    if question.is_trap:
        return {} if row["refused"] else {"answered": True}
    found: dict[str, Any] = {}
    if not found_all(question, row["retrieved"]):
        articles = {article_of(record) for record in row["retrieved"][:TOP]}
        groups = [list(dict.fromkeys(map(article_of, group))) for group in question.sources]
        found["missed"] = [group for group in groups if not articles & set(group)]
    if row["refused"]:
        found["refused"] = True
    else:
        wanted = {article_of(record) for group in question.sources for record in group}
        extra = [article_of(record) for record in row["cited"] if article_of(record) not in wanted]
        if extra:
            found["extra"] = list(dict.fromkeys(extra))
    return found


def measure(questions: Sequence[Question], run: dict[str, dict[str, Any]]) -> dict[str, Rate]:
    results = [Result(r["id"], r["retrieved"], r["cited"], r["refused"]) for r in run.values()]
    return score(questions, results)


def compare(questions: Sequence[Question]) -> list[dict[str, Any]]:
    saved = json.loads((RESULTS / "final-search.json").read_text(encoding="utf-8"))
    methods = []
    for method, found in saved.items():
        hits = {q.id: found_all(q, found[q.id]) for q in questions}
        kinds = [[q.id for q in questions if q.kind == kind] for kind in TESTED]
        methods.append(
            {
                "method": method,
                "rate": rate(Rate(sum(hits.values()), len(hits))),
                "kinds": {
                    KINDS[kind]: [sum(hits[id_] for id_ in ids), len(ids)]
                    for kind, ids in zip(TESTED, kinds, strict=True)
                },
                "missed": [id_ for id_, hit in hits.items() if not hit],
            }
        )
    return methods


def summary() -> dict[str, Any]:
    check_lock()
    questions, development = load_questions("locked"), load_questions("dev")
    run = read_run(FINAL)
    review = json.loads((RESULTS / REVIEW).read_text(encoding="utf-8"))
    verdicts = Counter(entry["verdict"] for entry in review.values())
    valid = sum(not question.is_trap for question in questions)
    final, before = measure(questions, run), measure(development, read_run(DEVELOPMENT))
    return {
        "day": TODAY,
        "development": len(development),
        "regulations": {source.id: source.regulation for source in load_sources()},
        "search": compare([question for question in questions if question.kind in TESTED]),
        "measures": [
            {
                "name": name,
                "target": target,
                "final": rate(final[name]),
                "development": rate(before[name]),
            }
            for name, target in TARGETS.items()
        ],
        "reading": {
            "right": valid - sum(verdicts[name] for name in VERDICTS),
            **{name: verdicts[name] for name in VERDICTS},
            "valid": valid,
        },
        "median_seconds": round(median(row["seconds"] for row in run.values()), 1),
        "questions": [
            {
                "id": question.id,
                "kind": KINDS[question.kind],
                "question": question.question,
                "date": question.date or TODAY,
                "key": question.answer,
                "trap": TRAP_REASONS.get(question.trap_reason or ""),
                "text": run[question.id]["text"],
                "refused": run[question.id]["refused"],
                "cited": run[question.id]["cited"],
                "seconds": run[question.id]["seconds"],
                "note": review.get(question.id, {}).get("note", ""),
                "problems": problems(question, run[question.id]),
            }
            for question in questions
        ],
    }


def report(page: dict[str, Any]) -> str:
    """Return the figures of the README as text."""

    def line(name: str, rate: dict[str, float]) -> str:
        share, low, high = rate["hits"] / rate["total"], rate["low"], rate["high"]
        return f"{name}: {rate['hits']}/{rate['total']} ({share:.0%}, {low:.0%} to {high:.0%})"

    return "\n".join(
        [line(measure["name"], measure["final"]) for measure in page["measures"]]
        + [line(f"Search, {entry['method']}", entry["rate"]) for entry in page["search"]]
        + [f"Read against the key, {name}: {hits}" for name, hits in page["reading"].items()]
    )


def main(path: Path = PAGE_DATA) -> None:
    page = summary()
    path.write_text(json.dumps(page, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(report(page))
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
