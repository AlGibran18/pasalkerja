"""Compare the search methods on a question set.

uv run python -m pasalkerja.search.compare
"""

import argparse
import json

from pasalkerja.evaluation.questions import EVAL_DIR, KINDS, Question, check_lock, load_questions
from pasalkerja.evaluation.score import TOP, Rate, found_all
from pasalkerja.search.engine import DEFAULT_METHOD, METHODS, SearchEngine, in_force

REPORT = EVAL_DIR / "results" / "search.json"
FINAL_REPORT = EVAL_DIR / "results" / "final-search.json"
TESTED = ("direct", "time", "combined")
TODAY = "2026-12-26"  # the day the answer key was approved, so the result does not drift

Found = dict[str, dict[str, list[str]]]


def run(engine: SearchEngine, questions: list[Question]) -> Found:
    """Return the ids of the top records per method and question."""
    return {
        method: {
            question.id: [
                hit.record.id
                for hit in engine.search(question.question, question.date or TODAY, method, TOP)
            ]
            for question in questions
        }
        for method in METHODS
    }


def outdated(engine: SearchEngine, questions: list[Question]) -> int:
    """Count the questions whose first result was not in force, when search ignores the date."""
    first = [engine.search(question.question, None)[0].record for question in questions]
    pairs = zip(first, questions, strict=True)
    return sum(not in_force(record, question.date or TODAY) for record, question in pairs)


def recall(questions: list[Question], found: dict[str, list[str]]) -> Rate:
    return Rate(sum(found_all(question, found[question.id]) for question in questions), len(found))


def show(questions: list[Question], results: Found) -> str:
    lines = ["Recall@5"]
    for method, found in results.items():
        missed = [
            question.id for question in questions if not found_all(question, found[question.id])
        ]
        lines.append(f"\n{method}: {recall(questions, found)}")
        for kind in TESTED:
            group = [question for question in questions if question.kind == kind]
            hits = sum(found_all(question, found[question.id]) for question in group)
            lines.append(f"  {KINDS[kind]}: {hits}/{len(group)}")
        lines.append(f"  Missed: {', '.join(missed) or 'none'}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare the search methods.")
    parser.add_argument(
        "--check", action="store_true", help="fail if Recall@5 is lower than in the saved results"
    )
    parser.add_argument(
        "--locked", action="store_true", help="use the locked questions; only once, in stage 8"
    )
    options = parser.parse_args()
    report = REPORT
    if options.locked:
        check_lock()
        report = FINAL_REPORT
        if not options.check and report.exists():
            raise SystemExit("The locked questions were already searched. They are used once.")
    questions = [
        question
        for question in load_questions("locked" if options.locked else "dev")
        if question.kind in TESTED
    ]
    engine = SearchEngine()
    results = run(engine, questions)
    print(show(questions, results))
    print(
        f"\nWithout the date, the first result is not in force for {outdated(engine, questions)} "
        f"of {len(questions)} questions."
    )
    if options.check:
        saved = json.loads(report.read_text(encoding="utf-8"))
        for method in METHODS:
            now = recall(questions, results[method]).hits
            before = recall(questions, saved[method]).hits
            if now < before:
                raise SystemExit(f"\n{method}: Recall@5 fell from {before} to {now} questions")
        print(f"\nRecall@5 did not fall. The default method is {DEFAULT_METHOD}.")
    else:
        report.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
