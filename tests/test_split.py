import re

import pytest

from pasalkerja.corpus.build import Record, build_records, load_records, to_jsonl
from pasalkerja.corpus.clean import Line
from pasalkerja.corpus.split import PARAGRAPH, StructureError, join_lines, split_articles
from pasalkerja.sources import Source, load_sources

SOURCES = load_sources()
PRINTED_WITHOUT_FINAL_DOT = {
    "uu-13-2003/pasal-35/ayat-2",
    "uu-13-2003/pasal-46/ayat-2",
    "uu-13-2003/pasal-89/ayat-1",
    "uu-13-2003/pasal-149/ayat-1",  # the PDF itself stops at "jam penerim"
}
NO_ELUCIDATION = "uu-11-2020/pasal-154a/ayat-3"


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
        ("1", "KETENTUAN UMUM", [None]),
        ("2", "KETENTUAN UMUM", [1, 2]),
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


def test_a_slash_joins_two_words() -> None:
    assert join_lines(["hak pekerja/", "buruh dan"]) == "hak pekerja/buruh dan"


def test_sentence_that_closes_a_list_gets_its_own_line() -> None:
    assert join_lines(["berupa:", "a. satu; dan", "b. dua,", "¶ dicabut."]) == (
        "berupa:\na. satu; dan\nb. dua,\ndicabut."
    )


def test_stored_records_match_the_code(source: Source, records: list[Record]) -> None:
    assert to_jsonl(build_records(source)) == to_jsonl(records)


def test_every_article_is_present_in_order(source: Source, records: list[Record]) -> None:
    articles = list(dict.fromkeys(record.article for record in records))
    assert len(articles) == source.articles
    if source.amending_article:
        assert articles == sorted(articles, key=lambda name: (int(name.rstrip("ABCDEF")), name))
    else:
        assert articles == [str(number) for number in range(1, source.articles + 1)]
    assert len({record.id for record in records}) == len(records)
    pages = [record.source_page for record in records]
    assert pages == sorted(pages)


def test_every_record_is_complete(records: list[Record]) -> None:
    for record in records:
        assert re.match(r"[A-Z]", record.text), record.id
        assert record.text.endswith(".") or record.id in PRINTED_WITHOUT_FINAL_DOT
        assert re.match(r"[A-Z\"-]", record.elucidation) or record.id == NO_ELUCIDATION, record.id


def test_references_point_to_existing_paragraphs(source: Source, records: list[Record]) -> None:
    # The Job Creation laws also refer to articles of Law 13/2003 that they left alone.
    target = records + (load_records("uu-13-2003") if source.amending_article else [])
    known = {(record.article, record.paragraph) for record in target}
    articles = {record.article for record in target}
    for record in records:
        for article, paragraph in re.findall(
            r"dimaksud dalam Pasal (\d+[A-Z]?)(?: ayat \((\d+)\))?", record.text
        ):
            assert article in articles, record.id
            assert not paragraph or (article, int(paragraph)) in known, record.id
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
            assert not re.search(r"[a-z]/ |[a-z] /[A-Za-z]", text), record.id
