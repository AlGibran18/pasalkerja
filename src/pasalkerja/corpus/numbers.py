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
SCALES = {"ribu": 1_000, "juta": 1_000_000, "miliar": 10**9, "triliun": 10**12}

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
        parts = words.removesuffix(" persen").removesuffix(" rupiah").split(" koma ")
        values = [spelled_number(part) for part in parts]
        if None in values:
            continue
        # Law 13/2003 prints some amounts as "100.000.000.00".
        figure = re.sub(r"(?<=\d{3})[,.]00\.?$", "", match["figure"].removeprefix("Rp"))
        figure = figure.replace(".", "")
        expected = ",".join(map(str, values)) + ("%" if words.endswith(" persen") else "")
        if figure != expected:
            conflicts.append(match[0])
    return conflicts
