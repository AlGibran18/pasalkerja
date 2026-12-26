"""Read spelled-out Indonesian numbers.

Indonesian laws write "2 (dua)" and "50% (lima puluh persen)", so the words can check the digits.
"""

import re

UNITS = {
    word: value
    for value, word in enumerate(
        "nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas".split()
    )
}
MULTIPLIERS = {"puluh": 10, "ratus": 100}
SCALES = {"ribu": 1_000, "juta": 1_000_000, "miliar": 1_000_000_000}

SPELLED = re.compile(r"(?P<figure>\S+)\s\((?P<words>[a-z]+(?:\s[a-z]+)*)\)")


def spelled_number(words: str) -> int | None:
    """Return the value of a spelled-out number, or None for any other text."""
    total = group = unit = 0
    for word in words.replace("seratus", "satu ratus").replace("seribu", "satu ribu").split():
        if word in UNITS:
            unit = UNITS[word]
        elif word == "belas":
            unit += 10
        elif word in MULTIPLIERS:
            group += unit * MULTIPLIERS[word]
            unit = 0
        elif word in SCALES:
            total += (group + unit) * SCALES[word]
            group = unit = 0
        else:
            return None
    return total + group + unit


def number_conflicts(text: str) -> list[str]:
    """List each place where the digits and the words name different numbers."""
    conflicts = []
    for match in SPELLED.finditer(text):
        words = match["words"]
        value = spelled_number(words.removesuffix(" persen").removesuffix(" rupiah"))
        if value is None:
            continue
        figure = match["figure"].removeprefix("Rp").removesuffix(",00").replace(".", "")
        expected = f"{value}%" if words.endswith(" persen") else str(value)
        if figure != expected:
            conflicts.append(match[0])
    return conflicts
