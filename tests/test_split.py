import re

import pytest

from pasalkerja.corpus.build import Record, build_records, load_records, to_jsonl
from pasalkerja.corpus.clean import Line
from pasalkerja.corpus.split import PARAGRAPH, StructureError, join_lines, split_articles
from pasalkerja.sources import Source, load_sources

SOURCES = load_sources()


def lines(*texts: str) -> list[Line]:
    return [Line(1, text) for text in texts]


@pytest.fixture(params=SOURCES, ids=lambda source: source.id)
def source(request: pytest.FixtureRequest) -> Source:
    assert isinstance(request.param, Source)
    return request.param


@pytest.fixture
def records(source: Source) -> list[Record]:
    return load_records(source.id)


def test_articles_and_paragraphs() -> None:
    articles = split_articles(
        lines(
            "BAB I",
            "KETENTUAN UMUM",
            "Pasal 1",
            "Sebagaimana dimaksud dalam",
            "Pasal 2",
            "ayat (1).",
            "Pasal 2",
            "(1) Sesuai dengan ayat",
            "(2) yang berlaku.",
            "(2) Selesai.",
        ),
        PARAGRAPH,
    )
    assert [(a.number, a.chapter_title, [u.number for u in a.units]) for a in articles] == [
        (1, "KETENTUAN UMUM", [None]),
        (2, "KETENTUAN UMUM", [1, 2]),
    ]
    assert join_lines(articles[0].units[0].lines) == "Sebagaimana dimaksud dalam Pasal 2 ayat (1)."


@pytest.mark.parametrize(
    "texts",
    [
        ("Pasal 1", "Isi.", "Pasal 3", "Isi."),
        ("Pasal 1", "(1) Satu.", "(3) Tiga."),
        ("Pasal 1", "(4) Satu."),
    ],
)
def test_a_gap_in_the_numbering_stops_the_build(texts: tuple[str, ...]) -> None:
    with pytest.raises(StructureError):
        split_articles(lines("BAB I", "UMUM", *texts), PARAGRAPH)


def test_list_items_and_compounds_are_joined_correctly() -> None:
    text = join_lines(["peraturan perundang-", "undangan berupa:", "a. satu;", "b. dua", "saja."])
    assert text == "peraturan perundang-undangan berupa:\na. satu;\nb. dua saja."


def test_sentence_that_closes_a_list_gets_its_own_line() -> None:
    assert join_lines(["berupa:", "a. satu; dan", "b. dua,", "¶ dicabut."]) == (
        "berupa:\na. satu; dan\nb. dua,\ndicabut."
    )


def test_stored_records_match_the_code(source: Source, records: list[Record]) -> None:
    assert to_jsonl(build_records(source)) == to_jsonl(records)


def test_every_article_is_present_in_order(source: Source, records: list[Record]) -> None:
    assert list(dict.fromkeys(record.article for record in records)) == list(
        range(1, source.articles + 1)
    )
    assert len({record.id for record in records}) == len(records)
    pages = [record.source_page for record in records]
    assert pages == sorted(pages)


def test_every_record_is_complete(records: list[Record]) -> None:
    for record in records:
        assert re.fullmatch(r"[A-Z].+\.", record.text, flags=re.DOTALL), record.id
        assert re.match(r"[A-Z\"]", record.elucidation), record.id


def test_references_point_to_existing_paragraphs(records: list[Record]) -> None:
    known = {(record.article, record.paragraph) for record in records}
    articles = {record.article for record in records}
    for record in records:
        for article, paragraph in re.findall(
            r"dimaksud dalam Pasal (\d+)(?: ayat \((\d+)\))?", record.text
        ):
            assert int(article) in articles, record.id
            assert not paragraph or (int(article), int(paragraph)) in known, record.id
        for paragraph in re.findall(r"pada ayat \((\d+)\)", record.text):
            assert (record.article, int(paragraph)) in known, record.id


def test_contract_limits_read_from_the_official_pages() -> None:
    texts = {record.id: record.text for source in SOURCES for record in load_records(source.id)}
    assert texts["uu-27-2026/pasal-82/ayat-2"] == (
        "Jangka waktu atau selesainya suatu pekerjaan tertentu sebagaimana dimaksud pada ayat (1) "
        "ditentukan paling lama 2 (dua) tahun dan hanya dapat diperpanjang 2 (dua) kali dengan "
        "masing-masing perpanjangan paling lama 1 (satu) tahun."
    )
    assert texts["pp-35-2021/pasal-8/ayat-1"].endswith("paling lama 5 (lima) tahun.")
    assert texts["uu-27-2026/pasal-311"].endswith("\ndicabut dan dinyatakan tidak berlaku.")
    assert "\ni. tanda tangan para pihak dalam PKWT." in texts["pp-35-2021/pasal-13"]
    assert "masa kerja/12 x 1 (satu) bulan Upah" in texts["pp-35-2021/pasal-16/ayat-1"]


def test_no_stray_punctuation(records: list[Record]) -> None:
    for record in records:
        for text in (record.text, record.elucidation):
            assert not re.search(r"\s[.,;:)]", text), record.id
            assert text.count("(") == text.count(")"), record.id
