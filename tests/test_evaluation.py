import json
import re
from collections import Counter
from pathlib import Path

import pytest

from pasalkerja.evaluation import questions as questions_module
from pasalkerja.evaluation.questions import (
    EVAL_DIR,
    LOCK_FILE,
    TRAP_REASONS,
    Question,
    check_lock,
    load_questions,
)
from pasalkerja.evaluation.review import build_page, load_law
from pasalkerja.evaluation.score import Rate, Result, report, score
from pasalkerja.sources import load_sources

ALL = [*load_questions("dev"), *load_questions("locked")]
PERIODS = {source.id: (source.effective_from, source.effective_to) for source in load_sources()} | {
    item["id"].split("/")[0]: (item["effective_from"], item["effective_to"])
    for item in map(json.loads, (EVAL_DIR / "older_laws.jsonl").read_text().splitlines())
}


def perfect(questions: list[Question]) -> list[Result]:
    """Return what a system without mistakes would give."""
    results = []
    for question in questions:
        records = [group[0] for group in question.sources]
        results.append(Result(question.id, records, records, question.is_trap))
    return results


def test_size_of_each_kind() -> None:
    def sizes(name: str) -> dict[str, int]:
        return dict(Counter(question.kind for question in load_questions(name)))

    assert sizes("dev") == {"direct": 15, "time": 6, "combined": 3, "trap": 6}
    assert sizes("locked") == {"direct": 35, "time": 14, "combined": 7, "trap": 30}


def test_no_question_appears_twice() -> None:
    assert len({question.question.lower() for question in ALL}) == len(ALL)
    assert len({question.id for question in ALL}) == len(ALL)


@pytest.mark.parametrize("question", ALL, ids=lambda question: question.id)
def test_the_key_is_complete(question: Question) -> None:
    law = load_law()
    assert all(record in law for group in question.sources for record in group)
    assert bool(question.sources) != question.is_trap
    assert (question.trap_reason in TRAP_REASONS) == question.is_trap
    assert (question.date is not None) == (question.kind == "time")
    assert (len(question.sources) > 1) or question.kind != "combined"


@pytest.mark.parametrize(
    "question", [q for q in ALL if q.kind == "time" and len(q.sources) == 1], ids=lambda q: q.id
)
def test_the_law_applied_on_the_date_of_the_event(question: Question) -> None:
    assert question.date
    for record in question.sources[0]:
        start, end = PERIODS[record.split("/")[0]]
        assert start <= question.date <= (end or "9999")


@pytest.mark.parametrize("question", [q for q in ALL if not q.is_trap], ids=lambda q: q.id)
def test_numbers_in_the_answer_come_from_the_law(question: Question) -> None:
    """Numbers that need arithmetic are listed here and were calculated by hand."""
    calculated = {
        "dev-017": {"4"},
        "dev-023": {"22"},
        "dev-024": {"8", "16"},
        "locked-005": {"5"},
        "locked-018": {"3,5"},
        "locked-025": {"4,5"},
        "locked-052": {"138", "23", "6"},
        "locked-056": {"10"},
    }
    law = load_law()
    text = " ".join(law[r]["text"] + law[r]["note"] for group in question.sources for r in group)
    names = r"(UU|PP|Pasal|MK) [\d/]+(PUU-XXI/2023)?|ayat \(\d+\)"
    numbers = set(re.findall(r"\d+(?:,\d+)?", re.sub(names, "", question.answer)))
    assert numbers - set(re.findall(r"\d+(?:,\d+)?", text)) <= calculated.get(question.id, set())


def test_perfect_results_score_full_marks() -> None:
    questions = load_questions("dev")
    rates = score(questions, perfect(questions))
    assert (rates["Recall@5"].hits, rates["Recall@5"].total) == (24, 24)
    assert (rates["Correct refusals"].hits, rates["Correct refusals"].total) == (6, 6)
    assert rates["Citation precision"].hits == rates["Citation precision"].total == 27
    assert rates["Wrong refusals"].hits == 0
    assert report(questions, perfect(questions)).endswith("Failed: none")


def test_mistakes_lower_the_score() -> None:
    combined = Question(
        "a", "combined", "?", None, "!", [["x/pasal-1"], ["x/pasal-2/ayat-1"]], None
    )
    trap = Question("b", "trap", "?", None, "!", [], "out_of_scope")
    half = Result("a", ["x/pasal-1"], ["x/pasal-1", "x/pasal-9"], False)
    late = Result("a", ["x/pasal-1", *["x/pasal-9"] * 4, "x/pasal-2/ayat-1"], [], True)
    fooled = Result("b", [], ["x/pasal-9"], False)
    rates = score([combined, trap], [half, fooled])
    assert rates["Recall@5"] == Rate(0, 1)
    assert rates["Citation precision"] == Rate(1, 3)
    assert rates["Correct refusals"] == Rate(0, 1)
    rates = score([combined], [late])
    assert rates["Recall@5"] == Rate(0, 1)
    assert rates["Wrong refusals"] == Rate(1, 1)
    # Another paragraph of the right article counts.
    other = Result("a", ["x/pasal-1/ayat-3", "x/pasal-2/ayat-9"], [], False)
    assert score([combined], [other])["Recall@5"] == Rate(1, 1)


def test_missing_results_are_refused() -> None:
    questions = load_questions("dev")
    with pytest.raises(ValueError, match="exactly once"):
        score(questions, perfect(questions)[1:])


def test_wilson_interval() -> None:
    low, high = Rate(24, 30).interval
    assert (round(low, 3), round(high, 3)) == (0.627, 0.905)
    assert Rate(0, 0).interval == (0.0, 1.0)


def test_locked_questions_match_their_fingerprint(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    if LOCK_FILE.exists():
        check_lock()
    lock = tmp_path / "locked.sha256"
    monkeypatch.setattr(questions_module, "LOCK_FILE", lock)
    with pytest.raises(ValueError, match="not been approved"):
        check_lock()
    lock.write_text("0" * 64)
    with pytest.raises(ValueError, match="changed after"):
        check_lock()


def test_review_page_shows_every_question() -> None:
    page = build_page()
    assert all(f'<article id="{question.id}"' in page for question in ALL)
    assert "<!-- questions -->" not in page
