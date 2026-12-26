import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from pasalkerja.answer.answer import plain
from pasalkerja.demo import DEMO, PAGES, PERIODS, QUESTIONS, WARNINGS, Entry, build
from pasalkerja.evaluation.questions import load_questions
from pasalkerja.search.engine import SearchEngine, in_force, notes_on


@pytest.fixture(scope="module")
def engine() -> SearchEngine:
    return SearchEngine()


@pytest.fixture(scope="module")
def entries() -> list[Entry]:
    stored = json.loads(DEMO.read_text(encoding="utf-8"))
    return [Entry.model_validate(entry) for entry in stored["entries"]]


@pytest.mark.parametrize(("start", "end", "day"), PERIODS)
def test_every_date_in_a_period_has_the_same_rules(
    engine: SearchEngine, start: str, end: str | None, day: str
) -> None:
    def rules(on: str) -> list[tuple[str, list[str]]]:
        return [(r.id, notes_on(r, on)) for r in engine.records if in_force(r, on)]

    assert rules(start) == rules(day) == rules(end or "9999-12-31")
    changes = {r.effective_from for r in engine.records}
    changes |= {
        str(date.fromisoformat(r.effective_to) + timedelta(1))
        for r in engine.records
        if r.effective_to
    }
    assert not [change for change in changes if start < change <= (end or "9999-12-31")]


def test_the_stored_answers_are_complete_and_true_to_the_law(
    engine: SearchEngine, entries: list[Entry]
) -> None:
    records = {record.id: record for record in engine.records}
    assert [(entry.label, entry.question) for entry in entries] == QUESTIONS
    for entry in entries:
        assert [(s.start, s.end, s.answer.date) for s in entry.answers] == PERIODS
        for stored in entry.answers:
            assert stored.answer.text
            assert stored.answer.refused == (not stored.answer.citations)
            for citation in stored.answer.citations:
                record = records[citation.id]
                assert in_force(record, stored.answer.date)
                assert citation.text == record.text
                sources = plain(" ".join([record.text, record.elucidation, *citation.notes]))
                assert plain(citation.quote) in sources


def test_every_known_mistake_carries_its_warning(entries: list[Entry]) -> None:
    shown = {(e.label, s.start): s.warning for e in entries for s in e.answers if s.warning}
    assert shown == WARNINGS


def test_the_demo_uses_no_locked_question() -> None:
    locked = {question.question for question in load_questions("locked")}
    assert not locked & {question for _, question in QUESTIONS}


def test_the_built_demo_needs_no_server(tmp_path: Path, entries: list[Entry]) -> None:
    (tmp_path / "index.html").write_text("<head><title>PasalKerja</title></head>")
    build(tmp_path)
    for name in PAGES:
        page = (tmp_path / name / "index.html").read_text()
        assert page.count("Content-Security-Policy") == 1
    for entry in entries:
        for stored in entry.answers:
            for citation in stored.answer.citations:
                for scan in citation.scans:
                    assert (tmp_path / scan.image.lstrip("/")).stat().st_size > 10_000
