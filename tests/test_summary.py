import json
import re

import pytest

from pasalkerja.evaluation.questions import EVAL_DIR, Question
from pasalkerja.evaluation.summary import PAGE_DATA, VERDICTS, problems, summary

QUESTION = Question("q", "direct", "?", None, "", [["a/pasal-1/ayat-1"], ["b/pasal-2"]], None)
TRAP = Question("t", "trap", "?", None, "", [], "out_of_scope")


def row(retrieved: list[str], cited: list[str], refused: bool = False) -> dict[str, object]:
    return {"retrieved": retrieved, "cited": cited, "refused": refused}


def test_the_page_shows_the_saved_results() -> None:
    assert json.loads(PAGE_DATA.read_text(encoding="utf-8")) == json.loads(json.dumps(summary()))


def test_the_claims_about_targets_are_true() -> None:
    """The page says: every target is met, every interval crosses it, development was better."""
    for measure in summary()["measures"]:
        upper = measure["name"] == "Wrong refusals"
        final, before = measure["final"], measure["development"]
        share, earlier = (part["hits"] / part["total"] for part in (final, before))
        assert share <= measure["target"] if upper else share >= measure["target"]
        assert final["low"] < measure["target"] < final["high"]
        assert share > earlier if upper else share < earlier


def test_the_reading_covers_every_wrong_result() -> None:
    page = summary()
    assert sum(page["reading"][name] for name in ("right", *VERDICTS)) == page["reading"]["valid"]
    for question in page["questions"]:
        missed = question["problems"].keys() & {"missed", "refused", "answered"}
        assert question["note"] or not missed, question["id"]


@pytest.mark.parametrize("name", ["README.md", "README.id.md", "docs/ANSWERS.md"])
def test_the_documents_quote_the_saved_results(name: str) -> None:
    text = (EVAL_DIR.parent / name).read_text(encoding="utf-8")
    page = summary()
    rates = [m["final"] for m in page["measures"]] + [m["rate"] for m in page["search"]]
    for rate in rates if name != "docs/ANSWERS.md" else rates[:4]:
        assert re.search(rf"\b{rate['hits']}(/| of | dari ){rate['total']}\b", text), rate


def test_problems_follow_the_measures() -> None:
    both = ["a/pasal-1/ayat-3", "b/pasal-2"]
    assert problems(QUESTION, row(both, both)) == {}
    assert problems(QUESTION, row(both[:1], ["c/pasal-9"])) == {
        "missed": [["b/pasal-2"]],
        "extra": ["c/pasal-9"],
    }
    assert problems(QUESTION, row(both, [], refused=True)) == {"refused": True}
    assert problems(TRAP, row(both, [], refused=True)) == {}
    assert problems(TRAP, row(both, both)) == {"answered": True}
