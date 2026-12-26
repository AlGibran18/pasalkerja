from io import BytesIO

import pytest
from PIL import Image

from pasalkerja.corpus.build import Record
from pasalkerja.scan import Scans, Word, align, plain_words
from pasalkerja.search.engine import SearchEngine


@pytest.fixture(scope="module")
def scans() -> Scans:
    return Scans()


@pytest.fixture(scope="module")
def records() -> dict[str, Record]:
    return {record.id: record for record in SearchEngine().records}


def words(text: str) -> list[Word]:
    return [Word(word, 1, 0, 0, 0, 0) for word in plain_words(text)]


def found(wanted: str, page: str) -> str:
    return " ".join(word.text for word in align(plain_words(wanted), words(page)))


def test_misread_words_stay_in_the_quote() -> None:
    page = "pasal 82 jangka waktu paling 1ama 2 dua tahun dan seterusnya"
    assert found("jangka waktu paling lama 2 dua tahun", page) == (
        "jangka waktu paling 1ama 2 dua tahun"
    )


def test_a_page_header_is_left_out_of_the_quote() -> None:
    page = "upah dibayar oleh pengusaha presiden republik indonesia 27 setiap bulan kepada pekerja"
    assert found("upah dibayar oleh pengusaha setiap bulan kepada pekerja", page) == (
        "upah dibayar oleh pengusaha setiap bulan kepada pekerja"
    )


def test_another_text_is_not_marked() -> None:
    assert found("jangka waktu paling lama dua tahun", "upah lembur dibayar tiap jam") == ""


def test_a_quote_is_marked_line_by_line(scans: Scans, records: dict[str, Record]) -> None:
    quote = "hanya dapat diperpanjang 2 (dua) kali"
    [mark] = scans.find(records["uu-27-2026/pasal-82/ayat-2"], quote)
    assert mark.page == 37
    assert 1 <= len(mark.boxes) <= 2
    tops = [box.top for box in mark.boxes]
    assert tops == sorted(tops)


def test_a_quote_can_continue_on_the_next_page(scans: Scans, records: dict[str, Record]) -> None:
    record = records["uu-6-2023/pasal-153/ayat-1"]
    marks = scans.find(record, record.text)
    assert len(marks) > 1
    assert [mark.page for mark in marks] == list(range(marks[0].page, marks[0].page + len(marks)))


def test_a_quote_from_elsewhere_gets_no_mark(scans: Scans, records: dict[str, Record]) -> None:
    assert scans.find(records["uu-27-2026/pasal-82/ayat-2"], "Upah lembur dibayar tiap jam") == []


def test_nearly_every_paragraph_can_be_marked(scans: Scans, records: dict[str, Record]) -> None:
    """The rest are pages that were misread too badly. They are shown without a mark."""
    tried = missed = 0
    for record in list(records.values())[::5]:
        if not scans.has(record.id.split("/")[0], record.source_page):
            continue
        marks = scans.find(record, " ".join(plain_words(record.text)[-12:]))
        tried += 1
        missed += not marks
        for box in (box for mark in marks for box in mark.boxes):
            assert 0 <= box.left < box.right <= 100
            assert 0 <= box.top < box.bottom <= 100
    assert tried > 200
    assert missed / tried < 0.03


def test_a_page_becomes_a_readable_picture(scans: Scans) -> None:
    content = scans.image("uu-27-2026", 37)
    with Image.open(BytesIO(content)) as picture:
        assert picture.format == "WEBP"
        assert picture.width > 1200
    assert len(content) < 400_000


@pytest.mark.parametrize(
    ("source", "page"),
    [("uu-27-2026", 0), ("uu-27-2026", 9999), ("../uu-27-2026", 1), ("perppu-2-2022", 1)],
)
def test_only_stored_pages_exist(scans: Scans, source: str, page: int) -> None:
    assert not scans.has(source, page)
