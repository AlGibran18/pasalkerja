from datetime import date
from pathlib import Path

import pymupdf
import pytest

from pasalkerja.sources import RAW_DIR, Source, load_sources, verified_pdf

SOURCES = load_sources()


@pytest.mark.parametrize("source", SOURCES, ids=lambda source: source.id)
def test_pdf_matches_its_record(source: Source) -> None:
    with pymupdf.open(stream=verified_pdf(source)) as document:
        assert document.page_count == source.pages
    assert source.url.startswith("https://jdih.kemnaker.go.id/")
    date.fromisoformat(source.downloaded_on)


def test_every_pdf_is_recorded() -> None:
    assert {path.name for path in RAW_DIR.glob("*.pdf")} == {source.file for source in SOURCES}


def test_changed_pdf_is_rejected(tmp_path: Path) -> None:
    source = SOURCES[0]
    (tmp_path / source.file).write_bytes(verified_pdf(source) + b"\n")
    with pytest.raises(ValueError, match="SHA-256"):
        verified_pdf(source, tmp_path)
