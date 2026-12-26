from datetime import date, timedelta
from pathlib import Path

import pymupdf
import pytest

from pasalkerja.sources import RAW_DIR, Source, load_sources, verified_pdf

SOURCES = load_sources()
STORED = [source for source in SOURCES if source.in_repository]


@pytest.mark.parametrize("source", STORED, ids=lambda source: source.id)
def test_pdf_matches_its_record(source: Source) -> None:
    with pymupdf.open(stream=verified_pdf(source)) as document:
        assert document.page_count == source.pages
    assert source.url.startswith("https://jdih.kemnaker.go.id/")
    date.fromisoformat(source.downloaded_on)


def test_every_pdf_is_recorded() -> None:
    assert {path.name for path in RAW_DIR.glob("*.pdf")} == {source.file for source in STORED}


def test_periods_follow_each_other() -> None:
    """The Job Creation laws replaced each other without a gap, up to Law 27/2026."""
    amending = [source for source in SOURCES if source.amending_article]
    for older, newer in zip(amending, [*amending[1:], SOURCES[0]], strict=True):
        assert older.effective_to
        assert date.fromisoformat(older.effective_to) + timedelta(days=1) == date.fromisoformat(
            newer.effective_from
        )


def test_changed_pdf_is_rejected(tmp_path: Path) -> None:
    source = SOURCES[0]
    (tmp_path / source.file).write_bytes(verified_pdf(source) + b"\n")
    with pytest.raises(ValueError, match="SHA-256"):
        verified_pdf(source, tmp_path)
