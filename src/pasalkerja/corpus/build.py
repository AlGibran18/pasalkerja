"""Write one JSON line per paragraph of law to data/processed.

uv run python -m pasalkerja.corpus.build
"""

import json
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from functools import cache
from pathlib import Path
from string import ascii_uppercase

from pasalkerja.corpus.amend import Item, split_amendments
from pasalkerja.corpus.clean import clean_document, load_corrections
from pasalkerja.corpus.ocr import load_readings
from pasalkerja.corpus.split import Article, StructureError, join_lines, split_document
from pasalkerja.sources import RAW_DIR, Source, load_sources

PROCESSED_DIR = RAW_DIR.parent / "processed"
ORIGINAL = "uu-13-2003"  # the law that the Job Creation laws amend
# Paragraphs that the printed elucidation skips.
MISSING_IN_PRINT = {("uu-11-2020", "154A", 3)}


@dataclass(frozen=True)
class Record:
    id: str
    regulation: str
    chapter: str
    chapter_title: str
    article: str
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


def elucidation_of(source_id: str, article: Article, paragraph: int | None) -> tuple[str, int]:
    """Return the elucidation of a paragraph.

    Text that covers the whole article is given to each of its paragraphs.
    """
    units = article.units
    if len(units) == 1 and units[0].number is None:
        return join_lines(units[0].lines), units[0].page
    for unit in units:
        if unit.number == paragraph:
            return join_lines(unit.lines), unit.page
    if (source_id, article.number, paragraph) in MISSING_IN_PRINT:
        return "", units[-1].page
    raise StructureError(f"Pasal {article.number} ayat {paragraph} has no elucidation")


def read_law(source: Source) -> tuple[list[Item], list[Article], list[Article]]:
    """Return the amendment items, the articles, and their elucidation."""
    lines, _ = clean_document(load_readings(source.id), load_corrections(source.id))
    items: list[Item] = []
    if source.amending_article:
        items, body, elucidations = split_amendments(lines, int(source.amending_article))
        # An amended article belongs to the chapter it has in the original law.
        chapters = {article.number: article for article in read_law(original_law())[1]}
        for article in body:
            original = chapters[article.number.rstrip(ascii_uppercase)]
            article.chapter, article.chapter_title = original.chapter, original.chapter_title
    else:
        body, elucidations = split_document(lines)
    if len(body) != source.articles:
        raise StructureError(f"{source.id} has {len(body)} articles, expected {source.articles}")
    return items, body, elucidations


@cache
def original_law() -> Source:
    return next(source for source in load_sources() if source.id == ORIGINAL)


@cache
def first_changes() -> dict[str, tuple[Source, bool]]:
    """Return, per article of Law 13/2003, the first law that changed it and if it was deleted."""
    changes: dict[str, tuple[Source, bool]] = {}
    for source in sorted(load_sources(), key=lambda source: source.effective_from):
        if source.amending_article:
            for item in read_law(source)[0]:
                for number in item.articles:
                    changes.setdefault(number, (source, item.deleted))
    return changes


def period_end(source: Source, article: str) -> tuple[str | None, str | None]:
    """Return the last day an article applied, and a note on what ended it."""
    if source.id != ORIGINAL or article not in first_changes():
        return source.effective_to, source.status_note
    change, deleted = first_changes()[article]
    last_day = date.fromisoformat(change.effective_from) - timedelta(days=1)
    return last_day.isoformat(), f"{'Dihapus' if deleted else 'Diubah'} oleh {change.regulation}."


def build_records(source: Source) -> list[Record]:
    _, body, elucidations = read_law(source)
    records = []
    for article, elucidation in zip(body, elucidations, strict=True):
        effective_to, status_note = period_end(source, article.number)
        for unit in article.units:
            suffix = "" if unit.number is None else f"/ayat-{unit.number}"
            note, note_page = elucidation_of(source.id, elucidation, unit.number)
            records.append(
                Record(
                    id=f"{source.id}/pasal-{article.number.lower()}{suffix}",
                    regulation=source.regulation,
                    chapter=article.chapter,
                    chapter_title=article.chapter_title,
                    article=article.number,
                    paragraph=unit.number,
                    text=join_lines(unit.lines),
                    elucidation=note,
                    effective_from=source.effective_from,
                    effective_to=effective_to,
                    status=source.status,
                    status_note=status_note,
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
