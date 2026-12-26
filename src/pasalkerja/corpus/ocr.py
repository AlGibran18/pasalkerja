"""Read the pages twice: with Tesseract, and from the text layer of the PDF.

A PDF whose text was typed, not scanned, needs only the second reading.

The result is stored in the repository, so the later steps need neither Tesseract nor PyMuPDF
and give the same output everywhere. Run it again only when a source PDF changes:

    uv run python -m pasalkerja.corpus.ocr
"""

import json
import os
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from pasalkerja.sources import RAW_DIR, Source, check, load_sources, verified_pdf

OCR_DIR = RAW_DIR.parent / "ocr"
DPI = 300
LINE_TOLERANCE = 4  # points between the bottoms of two words on one line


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


def printed_lines(words: list[tuple[Any, ...]]) -> str:
    """Rebuild the lines from the place of each word, because a PDF may store them out of order."""
    lines: list[list[tuple[Any, ...]]] = []
    for word in sorted(words, key=lambda word: word[3]):
        if lines and word[3] - lines[-1][-1][3] < LINE_TOLERANCE:
            lines[-1].append(word)
        else:
            lines.append([word])
    return "\n".join(" ".join(word[4] for word in sorted(line)) for line in lines) + "\n"


def read_pdf(source: Source, content: bytes) -> list[PageReading]:
    import pymupdf

    with pymupdf.open(stream=content) as document:
        numbers = [n for n in range(1, len(document) + 1) if source.reads(n)]
        if source.text == "native":
            embedded = [printed_lines(document[n - 1].get_text("words")) for n in numbers]
            texts = [""] * len(numbers)
        else:
            embedded = [document[number - 1].get_text() for number in numbers]
            images = (
                document[number - 1].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY).tobytes("png")
                for number in numbers
            )
            with ThreadPoolExecutor(os.cpu_count()) as pool:
                texts = list(pool.map(tesseract, images))
    return [PageReading(*row) for row in zip(numbers, texts, embedded, strict=True)]


def fetch_pdf(source: Source) -> bytes:
    if source.in_repository:
        return verified_pdf(source)
    with urllib.request.urlopen(source.url) as response:
        return check(source, response.read())


def load_readings(source_id: str, ocr_dir: Path = OCR_DIR) -> list[PageReading]:
    lines = (ocr_dir / f"{source_id}.jsonl").read_text(encoding="utf-8").splitlines()
    return [PageReading(**json.loads(line)) for line in lines]


def main() -> None:
    OCR_DIR.mkdir(exist_ok=True)
    for source in load_sources():
        readings = read_pdf(source, fetch_pdf(source))
        rows = [json.dumps(asdict(reading), ensure_ascii=False) + "\n" for reading in readings]
        (OCR_DIR / f"{source.id}.jsonl").write_text("".join(rows), encoding="utf-8", newline="\n")
        print(f"{source.id}: {len(readings)} pages")


if __name__ == "__main__":
    main()
