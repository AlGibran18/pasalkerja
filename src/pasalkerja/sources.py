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
    # "native" text was typed into the PDF. "ocr" text has to be read from a scan.
    text: str
    # First and last page of each part that is read, or null for the whole PDF.
    pages_read: list[list[int]] | None
    # The article that amends Law 13/2003, or null for a law that stands alone.
    amending_article: str | None
    # A PDF too large for Git is downloaded when it is needed.
    in_repository: bool

    def reads(self, page: int) -> bool:
        return not self.pages_read or any(a <= page <= b for a, b in self.pages_read)


def load_sources(raw_dir: Path = RAW_DIR) -> list[Source]:
    records = json.loads((raw_dir / "sources.json").read_text(encoding="utf-8"))
    return [Source(**record) for record in records]


def verified_pdf(source: Source, raw_dir: Path = RAW_DIR) -> bytes:
    """Return the PDF, or fail if it is not the file that was recorded."""
    return check(source, (raw_dir / source.file).read_bytes())


def check(source: Source, content: bytes) -> bytes:
    digest = hashlib.sha256(content).hexdigest()
    if digest != source.sha256:
        raise ValueError(f"{source.file} has SHA-256 {digest}, expected {source.sha256}")
    return content
