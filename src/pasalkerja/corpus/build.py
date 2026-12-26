"""Write one JSON line per paragraph of law to data/processed.

uv run python -m pasalkerja.corpus.build
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from pasalkerja.corpus.clean import clean_document, load_corrections
from pasalkerja.corpus.ocr import load_readings
from pasalkerja.corpus.split import Article, StructureError, join_lines, split_document
from pasalkerja.sources import RAW_DIR, Source, load_sources

PROCESSED_DIR = RAW_DIR.parent / "processed"


@dataclass(frozen=True)
class Record:
    id: str
    regulation: str
    chapter: str
    chapter_title: str
    article: int
    paragraph: int | None
    text: str
    elucidation: str
    effective_from: str
    effective_to: str | None
    status: str
    status_note: str | None
    source_page: int
    elucidation_page: int
    source_sha256: str


def elucidation_of(article: Article, paragraph: int | None) -> tuple[str, int]:
    """Return the elucidation of a paragraph.

    Text that covers the whole article is given to each of its paragraphs.
    """
    units = article.units
    if len(units) == 1 and units[0].number is None:
        return join_lines(units[0].lines), units[0].page
    for unit in units:
        if unit.number == paragraph:
            return join_lines(unit.lines), unit.page
    raise StructureError(f"Pasal {article.number} ayat {paragraph} has no elucidation")


def build_records(source: Source) -> list[Record]:
    lines, _ = clean_document(load_readings(source.id), load_corrections(source.id))
    body, elucidations = split_document(lines)
    if len(body) != source.articles:
        raise StructureError(f"{source.id} has {len(body)} articles, expected {source.articles}")
    records = []
    for article, elucidation in zip(body, elucidations, strict=True):
        for unit in article.units:
            suffix = "" if unit.number is None else f"/ayat-{unit.number}"
            note, note_page = elucidation_of(elucidation, unit.number)
            records.append(
                Record(
                    id=f"{source.id}/pasal-{article.number}{suffix}",
                    regulation=source.regulation,
                    chapter=article.chapter,
                    chapter_title=article.chapter_title,
                    article=article.number,
                    paragraph=unit.number,
                    text=join_lines(unit.lines),
                    elucidation=note,
                    effective_from=source.effective_from,
                    effective_to=source.effective_to,
                    status=source.status,
                    status_note=source.status_note,
                    source_page=unit.page,
                    elucidation_page=note_page,
                    source_sha256=source.sha256,
                )
            )
    return records


def to_jsonl(records: list[Record]) -> str:
    return "".join(json.dumps(asdict(record), ensure_ascii=False) + "\n" for record in records)


def load_records(source_id: str, processed_dir: Path = PROCESSED_DIR) -> list[Record]:
    lines = (processed_dir / f"{source_id}.jsonl").read_text(encoding="utf-8").splitlines()
    return [Record(**json.loads(line)) for line in lines]


def main() -> None:
    PROCESSED_DIR.mkdir(exist_ok=True)
    for source in load_sources():
        records = build_records(source)
        path = PROCESSED_DIR / f"{source.id}.jsonl"
        path.write_text(to_jsonl(records), encoding="utf-8", newline="\n")
        print(f"{source.id}: {source.articles} articles, {len(records)} records")


if __name__ == "__main__":
    main()
