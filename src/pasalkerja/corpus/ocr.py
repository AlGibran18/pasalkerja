"""Read every page twice: with Tesseract, and from the hidden text layer of the PDF.

The result is stored in the repository, so the later steps need neither Tesseract nor PyMuPDF
and give the same output everywhere. Run it again only when a source PDF changes:

    uv run python -m pasalkerja.corpus.ocr
"""

import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from pasalkerja.sources import RAW_DIR, load_sources, verified_pdf

OCR_DIR = RAW_DIR.parent / "ocr"
DPI = 300


@dataclass(frozen=True)
class PageReading:
    page: int
    ocr: str
    embedded: str


def tesseract(image: bytes) -> str:
    return subprocess.run(
        ["tesseract", "-", "-", "-l", "ind", "--psm", "6"],
        input=image,
        capture_output=True,
        check=True,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    ).stdout.decode()


def read_pdf(content: bytes) -> list[PageReading]:
    import pymupdf

    with pymupdf.open(stream=content) as document:
        embedded = [page.get_text() for page in document]
        images = (
            page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY).tobytes("png") for page in document
        )
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            texts = list(pool.map(tesseract, images))
    pairs = zip(texts, embedded, strict=True)
    return [PageReading(number, *pair) for number, pair in enumerate(pairs, start=1)]


def load_readings(source_id: str, ocr_dir: Path = OCR_DIR) -> list[PageReading]:
    lines = (ocr_dir / f"{source_id}.jsonl").read_text(encoding="utf-8").splitlines()
    return [PageReading(**json.loads(line)) for line in lines]


def main() -> None:
    OCR_DIR.mkdir(exist_ok=True)
    for source in load_sources():
        readings = read_pdf(verified_pdf(source))
        rows = [json.dumps(asdict(reading), ensure_ascii=False) + "\n" for reading in readings]
        (OCR_DIR / f"{source.id}.jsonl").write_text("".join(rows), encoding="utf-8", newline="\n")
        print(f"{source.id}: {len(readings)} pages")


if __name__ == "__main__":
    main()
