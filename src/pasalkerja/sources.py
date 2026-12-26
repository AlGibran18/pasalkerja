"""The official PDFs and the record of where they came from."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

RAW_DIR = Path(__file__).parents[2] / "data" / "raw"


@dataclass(frozen=True)
class Source:
    id: str
    regulation: str
    title: str
    file: str
    url: str
    downloaded_on: str
    sha256: str
    pages: int
    articles: int
    effective_from: str
    effective_to: str | None
    status: str
    status_note: str | None


def load_sources(raw_dir: Path = RAW_DIR) -> list[Source]:
    records = json.loads((raw_dir / "sources.json").read_text(encoding="utf-8"))
    return [Source(**record) for record in records]


def verified_pdf(source: Source, raw_dir: Path = RAW_DIR) -> bytes:
    """Return the PDF, or fail if it is not the file that was recorded."""
    content = (raw_dir / source.file).read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if digest != source.sha256:
        raise ValueError(f"{source.file} has SHA-256 {digest}, expected {source.sha256}")
    return content
