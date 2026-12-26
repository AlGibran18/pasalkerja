import re
from collections import Counter

import pytest

from pasalkerja.corpus.clean import (
    Line,
    clean_document,
    clean_page,
    load_corrections,
    repair_items,
    repair_line,
)
from pasalkerja.corpus.numbers import number_conflicts
from pasalkerja.corpus.ocr import PageReading, load_readings
from pasalkerja.sources import load_sources

SOURCE_IDS = [source.id for source in load_sources()]


@pytest.mark.parametrize(
    ("read", "printed"),
    [
        ("(l) Dalam hal", "(1) Dalam hal"),
        ("b. 8 (delapan)jam", "b. 8 (delapan) jam"),
        ("(S5) Ketentuan", "(5) Ketentuan"),
        ("(4 Penentuan", "(4) Penentuan"),
        ("pada ayat (S5) dikenai", "pada ayat (5) dikenai"),
        ("Pekerja/ Buruh dan / atau", "Pekerja/Buruh dan/atau"),
        ("Pekerja/Serikat — Buruh |", "Pekerja/Serikat Buruh"),
        ("Pasal 231 huruf 1, Pemberi", "Pasal 231 huruf l, Pemberi"),
        ("1 (satu) tahun", "1 (satu) tahun"),
    ],
)
def test_line_rules(read: str, printed: str) -> None:
    assert repair_line(read) == printed


def test_page_furniture_is_dropped_and_percent_and_semicolons_are_restored() -> None:
    page = PageReading(
        page=7,
        ocr="£\nPRESIDEN\nREPUBLIK INDONESIA\n- 7 -\na. dibayar 1006 (seratus\npersen),\n"
        "b. dibayar 500 (lima puluh persen).\nPasal 8...\nSK No 1 A\n£",
        embedded="a. dibayar lOOo/o (seratus persen); b. dibayar 5O%o (lima puluh persen).",
    )
    assert clean_page(page) == [
        "a. dibayar 100% (seratus",
        "persen);",
        "b. dibayar 50% (lima puluh persen).",
    ]


def test_correction_must_match_exactly_once() -> None:
    page = PageReading(page=1, ocr="- 1 -\nsatu satu\nSK No 1 A", embedded="")
    with pytest.raises(ValueError, match="occurs 2 times"):
        clean_page(page, [("satu", "dua")])


def test_item_marks_follow_the_list_order() -> None:
    read = [
        "terdiri atas:",
        "a. satu,",
        "b. dua, dan",
        "Cc. tiga:",
        "l.jam pertama,",
        "2. jam kedua.",
    ]
    lines, unclear = repair_items([Line(1, text) for text in read])
    assert [line.text for line in lines] == [
        "terdiri atas:",
        "a. satu;",
        "b. dua; dan",
        "c. tiga:",
        "1. jam pertama;",
        "2. jam kedua.",
    ]
    assert unclear == []


def test_item_out_of_order_is_reported() -> None:
    _, unclear = repair_items([Line(1, "a. satu;"), Line(1, "d. empat.")])
    assert [line.text for line in unclear] == ["d. empat."]


@pytest.mark.parametrize("source_id", SOURCE_IDS)
def test_real_documents_have_consistent_numbers_and_lists(source_id: str) -> None:
    lines, unclear = clean_document(load_readings(source_id), load_corrections(source_id))
    first_page = next(line.page for line in lines if line.text in ("BAB I", "Pasal 81"))
    assert number_conflicts("\n".join(line.text for line in lines)) == []
    assert [
        line
        for line in unclear
        if line.page > first_page
        and "PASAL DEMI" not in line.text
        and not line.text.startswith("07.00")  # a time, not a list mark
        and "kekosongan hukum" not in line.text  # a list in the general elucidation
    ] == []


@pytest.mark.parametrize("source_id", SOURCE_IDS)
def test_ocr_dropped_no_line(source_id: str) -> None:
    """Compare the words of both readings on each page, whatever their order."""
    readings = load_readings(source_id)
    corrections = load_corrections(source_id)
    vocabulary = Counter(re.findall(r"[a-z]{4,}", " ".join(r.ocr for r in readings).lower()))
    for reading in readings[1:]:
        ours = Counter(
            re.findall(
                r"[a-z]{4,}",
                " ".join(clean_page(reading, corrections.get(reading.page, ()))).lower(),
            )
        )
        body = re.split(r"(?m)^\W*[-_]\W*\S{1,4}\W*[-_]\W*$", reading.embedded)[-1]
        theirs = Counter(re.findall(r"[a-z]{4,}", body.lower()))
        missing = {word: n for word, n in (theirs - ours).items() if vocabulary[word] >= 5}
        assert sum(missing.values()) <= 5, (reading.page, missing)
