import pytest

from pasalkerja.corpus.numbers import number_conflicts, spelled_number


@pytest.mark.parametrize(
    ("words", "value"),
    [
        ("nol", 0),
        ("sebelas", 11),
        ("dua belas", 12),
        ("dua puluh satu", 21),
        ("seratus", 100),
        ("seratus lima puluh", 150),
        ("lima belas juta", 15_000_000),
        ("dua ribu dua puluh enam", 2026),
        ("enam triliun", 6_000_000_000_000),
        ("sesuai dengan", None),
    ],
)
def test_spelled_number(words: str, value: int | None) -> None:
    assert spelled_number(words) == value


def test_digits_are_checked_against_the_words() -> None:
    assert number_conflicts("paling lama 2 (dua) tahun, 50% (lima puluh persen)") == []
    assert number_conflicts("sebesar Rp15.000.000,00 (lima belas juta rupiah)") == []
    assert number_conflicts("sebesar 1,75 (satu koma tujuh puluh lima) kali") == []
    assert number_conflicts("sebesar 1,15 (satu koma tujuh puluh lima) kali") == [
        "1,15 (satu koma tujuh puluh lima)"
    ]
    assert number_conflicts("paling lama 3 (dua) tahun") == ["3 (dua)"]
    assert number_conflicts("dibayar 500 (lima puluh persen)") == ["500 (lima puluh persen)"]
