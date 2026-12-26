import json

import numpy as np
import pytest

from pasalkerja.cli import main
from pasalkerja.corpus.build import Record, load_records
from pasalkerja.evaluation.questions import load_questions
from pasalkerja.search import compare
from pasalkerja.search.engine import METHODS, SearchEngine, fuse
from pasalkerja.search.keyword import KeywordIndex
from pasalkerja.search.passages import LIMIT, build_passages, pack
from pasalkerja.sources import load_sources


@pytest.fixture(scope="module")
def records() -> list[Record]:
    return [record for source in load_sources() for record in load_records(source.id)]


@pytest.fixture(scope="module")
def engine(records: list[Record]) -> SearchEngine:
    """Return an engine whose semantic index is the keyword index, so no model is needed."""
    engine = SearchEngine(records)
    engine.__dict__["semantic"] = engine.keyword
    return engine


def test_a_long_list_keeps_its_opening_line() -> None:
    items = [f"{number}. {'kata ' * 60}".strip() for number in range(8)]
    parts = pack("\n".join(["Syaratnya:", *items]))
    assert len(parts) > 1
    assert all(part.startswith("Syaratnya:\n") for part in parts)
    assert [line for part in parts for line in part.split("\n")[1:]] == items


def test_passages_hold_every_line_and_stay_short(records: list[Record]) -> None:
    passages = build_passages(records)
    assert {passage.record for passage in passages} == set(range(len(records)))
    for number, record in enumerate(records):
        text = "\n".join(passage.text for passage in passages if passage.record == number)
        assert all(line in text for line in record.text.split("\n"))
    assert max(len(passage.text) for passage in passages) < LIMIT * 1.3


def test_bm25_matches_a_hand_calculation() -> None:
    scores = KeywordIndex(["upah lembur", "upah", "cuti tahunan"]).score("Lembur?")
    # ln(1 + 2.5 / 1.5) * 2.5 / (1 + 1.5 * (0.25 + 0.75 * 2 / (5 / 3)))
    assert scores == pytest.approx([0.98083 * 2.5 / 2.725, 0, 0], abs=1e-4)


def test_fusion_uses_only_the_order() -> None:
    fused = fuse(np.array([9.0, 1.0, 5.0]), np.array([0.2, 0.1, 0.3]))
    assert fused == pytest.approx([1 / 61 + 1 / 62, 2 / 63, 1 / 62 + 1 / 61])


@pytest.mark.parametrize("method", METHODS)
def test_search_returns_distinct_articles(engine: SearchEngine, method: str) -> None:
    hits = engine.search("Uang pesangon dan uang penghargaan masa kerja", method)
    articles = {(hit.record.regulation, hit.record.article) for hit in hits}
    assert len(hits) == len(articles) == 5
    assert [hit.score for hit in hits] == sorted((hit.score for hit in hits), reverse=True)


def test_unknown_method_is_refused(engine: SearchEngine) -> None:
    with pytest.raises(ValueError, match="unknown search method"):
        engine.search("upah", "magic")


def test_saved_results_match_the_questions() -> None:
    saved = json.loads(compare.REPORT.read_text(encoding="utf-8"))
    tested = {question.id for question in load_questions("dev") if question.kind in compare.TESTED}
    assert set(saved) == set(METHODS)
    assert all(set(found) == tested for found in saved.values())


def test_check_fails_when_recall_falls(
    engine: SearchEngine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(compare, "SearchEngine", lambda: engine)
    monkeypatch.setattr("sys.argv", ["compare", "--check"])
    with pytest.raises(SystemExit, match="semantic: Recall@5 fell from 15 to 9"):
        compare.main()


def test_search_command_shows_the_article_and_page(
    engine: SearchEngine, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("pasalkerja.search.engine.SearchEngine", lambda: engine)
    main(["search", "masa percobaan"])
    output = capsys.readouterr().out
    assert output.startswith("1. PP 35/2021 Pasal 12 ayat (2), halaman 10\n")
    assert output.endswith("not legal advice.\n")
