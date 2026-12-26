import json

import numpy as np
import pytest

from pasalkerja.cli import main
from pasalkerja.corpus.build import Record, load_records
from pasalkerja.corpus.rulings import load_rulings
from pasalkerja.evaluation.questions import load_questions
from pasalkerja.search import compare
from pasalkerja.search.engine import METHODS, SearchEngine, fuse, in_force
from pasalkerja.search.keyword import KeywordIndex
from pasalkerja.search.passages import LIMIT, build_passages, pack
from pasalkerja.sources import load_sources

DAY = "2026-12-26"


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
    hits = engine.search("Uang pesangon dan uang penghargaan masa kerja", DAY, method)
    articles = {(hit.record.regulation, hit.record.article) for hit in hits}
    assert len(hits) == len(articles) == 5
    assert [hit.score for hit in hits] == sorted((hit.score for hit in hits), reverse=True)


def test_unknown_method_is_refused(engine: SearchEngine) -> None:
    with pytest.raises(ValueError, match="unknown search method"):
        engine.search("upah", DAY, "magic")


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
    with pytest.raises(SystemExit, match="semantic: Recall@5 fell from 21 to 13"):
        compare.main()


def test_every_date_has_one_version_of_each_article(records: list[Record]) -> None:
    """On any day, an article of Law 13/2003 comes from the original or one amending law."""
    for day in ("2003-03-25", "2020-11-01", "2020-11-02", "2022-12-30", "2023-03-31", "2026-10-27"):
        versions: dict[str, set[str]] = {}
        for record in records:
            if in_force(record, day) and record.regulation != "PP 35/2021":
                versions.setdefault(record.article, set()).add(record.regulation)
        assert all(len(regulations) == 1 for regulations in versions.values()), day
        assert "UU 27/2026" not in set().union(*versions.values())
        assert {"1", "59", "156", "193"} <= versions.keys()
    regulations = {record.regulation for record in records if in_force(record, "2026-10-28")}
    assert regulations == {"UU 27/2026", "PP 35/2021"}


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("day", ["2019-02-05", "2021-06-01", "2023-01-15", "2024-03-10", DAY])
def test_search_returns_only_law_in_force(engine: SearchEngine, method: str, day: str) -> None:
    hits = engine.search("Berapa lama perjanjian kerja waktu tertentu?", day, method)
    assert len(hits) == 5
    assert all(in_force(hit.record, day) for hit in hits)


def test_the_court_ruling_counts_from_its_own_date(engine: SearchEngine) -> None:
    question = "jangka waktu selesainya suatu pekerjaan tertentu tidak melebihi 5 (lima) tahun"

    def notes(day: str) -> list[str]:
        hits = engine.search(question, day, top=50)
        return [
            note
            for hit in hits
            if hit.record.id == "uu-6-2023/pasal-56/ayat-3"
            for note in hit.notes
        ]

    assert notes("2024-10-30") == []
    assert "paling lama 5 (lima) tahun" in notes("2024-10-31")[0]


def test_every_ruling_points_to_an_existing_paragraph(records: list[Record]) -> None:
    assert len(load_rulings()) == 21
    assert load_rulings().keys() <= {record.id for record in records}


def test_regulation_35_carries_a_warning_under_the_new_law(engine: SearchEngine) -> None:
    def notes(day: str) -> set[str]:
        hits = engine.search("Uang kompensasi pekerja PKWT", day, top=20)
        return {note for hit in hits if hit.record.regulation == "PP 35/2021" for note in hit.notes}

    assert notes("2026-10-27") == set()
    assert "sepanjang tidak bertentangan" in "".join(notes("2026-10-28"))


def test_nothing_is_found_before_the_oldest_law(engine: SearchEngine) -> None:
    assert engine.search("upah", "2003-03-24") == []


@pytest.fixture
def command(engine: SearchEngine, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("pasalkerja.search.engine.SearchEngine", lambda: engine)


@pytest.mark.usefixtures("command")
def test_search_command_uses_the_date(capsys: pytest.CaptureFixture[str]) -> None:
    main(["search", "masa percobaan", "--date", "2026-11-01"])
    output = capsys.readouterr().out
    assert "1. PP 35/2021 Pasal 12 ayat (2), halaman PDF 10\n" in output
    assert "Catatan: Berlaku sepanjang tidak bertentangan" in output
    assert output.endswith("not legal advice.\n")
    main(["search", "masa percobaan"])
    assert capsys.readouterr().out.startswith("Tanpa tanggal kejadian, dipakai aturan hari ini")


@pytest.mark.usefixtures("command")
def test_an_ongoing_contract_shows_both_rules(capsys: pytest.CaptureFixture[str]) -> None:
    main(["search", "perpanjangan jangka waktu", "--date", "2025-07-01", "--ongoing"])
    output = capsys.readouterr().out
    assert output.startswith("Belum pasti")
    assert output.count("== Aturan yang berlaku pada") == 2
    assert output.index("2025-07-01 ==") < output.index("UU 27/2026 Pasal")


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["upah", "--date", "2025-02-30"], "is not a date"),
        (["upah", "--ongoing"], "needs --date"),
        (["", "--date", "2025-02-28"], "question is empty"),
        ([" ?! "], "question is empty"),
    ],
)
def test_wrong_input_is_refused(
    arguments: list[str], message: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as stop:
        main(["search", *arguments])
    assert stop.value.code == 2
    assert message in capsys.readouterr().err


@pytest.mark.usefixtures("command")
def test_a_future_date_carries_a_warning(capsys: pytest.CaptureFixture[str]) -> None:
    main(["search", "upah", "--date", "2999-01-01"])
    assert capsys.readouterr().out.startswith("Tanggalnya belum tiba.")


def test_a_law_without_an_end_holds_on_the_last_possible_day() -> None:
    record = next(r for r in load_records("uu-27-2026") if r.effective_to is None)
    assert in_force(record, "9999-12-31")
