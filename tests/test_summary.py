import json

from pasalkerja.evaluation.questions import Question, load_questions
from pasalkerja.evaluation.summary import PAGE_DATA, problems, summary

QUESTION = Question("q", "direct", "?", None, "", [["a/pasal-1/ayat-1"], ["b/pasal-2"]], None)
TRAP = Question("t", "trap", "?", None, "", [], "out_of_scope")


def row(retrieved: list[str], cited: list[str], refused: bool = False) -> dict[str, object]:
    return {"retrieved": retrieved, "cited": cited, "refused": refused}


def test_the_page_shows_the_saved_results() -> None:
    assert json.loads(PAGE_DATA.read_text(encoding="utf-8")) == json.loads(json.dumps(summary()))


def test_the_page_holds_no_locked_question() -> None:
    text = PAGE_DATA.read_text(encoding="utf-8")
    assert not [q.id for q in load_questions("locked") if q.id in text or q.question in text]


def test_the_headline_about_targets_is_true() -> None:
    """The page says that every target is met, and that most intervals still cross it."""
    crossing = 0
    measures = summary()["measures"]
    for measure in measures:
        upper = measure["name"] == "Wrong refusals"
        for run in measure["runs"]:
            share = run["hits"] / run["total"]
            assert share <= measure["target"] if upper else share >= measure["target"]
            crossing += run["low"] < measure["target"] < run["high"]
    assert crossing > len(measures)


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
