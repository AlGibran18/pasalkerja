"""Clean the OCR text: drop the page furniture and repair known reading errors.

A rule may repair an error only if it has one possible meaning. Every other error that was found
by comparing the two readings is listed in data/corrections.json, after a look at the page image.
"""

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, replace
from difflib import SequenceMatcher
from pathlib import Path

from pasalkerja.corpus.numbers import spelled_number
from pasalkerja.corpus.ocr import PageReading
from pasalkerja.sources import RAW_DIR

CORRECTIONS_FILE = RAW_DIR.parent / "corrections.json"

PAGE_NUMBER = re.compile(r"\W*\d{1,3}\W*|- \S{1,5} -|2 -")
CATCHWORD = re.compile(r".{1,40}\.\s?\.")
PARAGRAPH_MARK = re.compile(r"^\W{0,2}\(([\dlISZ]{1,3})\)?(?=\s)")
ITEM_MARK = re.compile(
    r"^\W{0,2}(?P<mark>\d{1,2}(?!\.\d{3})|[A-Za-z]{1,2}|[jJ]+-?)\s?[.\-]{1,2}\s?(?:['—]\s)?(?=\S)"
)
AMENDMENT = re.compile(r"(\d+)\. ?(Ketentuan Pasal|Pasal|Di ?antara Pasal|Judul) ?\w")
LOST_DOT = re.compile(
    r"^([a-z]|1) (?:[^\w(]{1,2} ?)?(?!(?:dan|atau|sampai|terhadap|yang)\b)(?=[A-Za-z])"
)
PERCENT = re.compile(r"(?P<figure>\S+)(?P<gap>\s\()(?P<words>[a-z]+(?:\s[a-z]+)*)(?=\spersen\))")

NATIVE_FURNITURE = re.compile(
    r"BIROHUKUM|S\.kmart\.- Jendenl|KEMENTERIAN TENAGA KERJA DAN TRAHSMIGRASI RI"
    r"|Biro Hukum Sekretariat Jenderal|(?:\d+ )?Kementerian Ketenagakerjaan(?: \d+)?"
)

NATIVE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"[“”]"), '"'),
    (re.compile(r"\s(?=[:;,.)](?:\s|$|[;,.)]))"), ""),
    (re.compile(r"\.\.$"), "."),
    (re.compile(r"(?<=[a-z]-)\s(?=[a-z])|(?<=[a-z]/)\s(?=[A-Za-z])|(?<=[a-z])\s(?=/[A-Za-z])"), ""),
)
RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"[“”]"), '"'),
    # Specks and stretched spaces that OCR reads as marks.
    (re.compile(r"^[|:.,']\s(?=\S)|\s[|']$"), ""),
    (re.compile(r"\s—\s"), " "),
    # "Pekerja/ Buruh" and "dan / atau" have no space in print.
    (re.compile(r"(?<=[A-Za-z\d])\s?/\s?(?=[A-Za-z])"), "/"),
    (re.compile(r"\)(?=[A-Za-z])"), ") "),
    (re.compile(r"\([lI]\)"), "(1)"),
    (re.compile(r"\bayat \(S5?\)"), "ayat (5)"),
    (re.compile(r"\bAyat \(S5?\)"), "Ayat (5)"),
    (re.compile(r"\bhuruf [1|](?=[\s,;.]|$)"), "huruf l"),
    (re.compile(r"\bHuruf ?([a-z]{1,2})$"), r"Huruf \1"),
    (re.compile(r"^(Ayat \(\d+\))\W+$"), r"\1"),
    (re.compile(r"\s+"), " "),
)


@dataclass(frozen=True)
class Line:
    page: int
    text: str


def load_corrections(
    source_id: str, path: Path = CORRECTIONS_FILE
) -> dict[int, list[tuple[str, str]]]:
    corrections: dict[int, list[tuple[str, str]]] = {}
    for entry in json.loads(path.read_text(encoding="utf-8")):
        if entry["source"] == source_id:
            corrections.setdefault(entry["page"], []).append((entry["read"], entry["printed"]))
    return corrections


def restore_dots(lines: list[str]) -> list[str]:
    """Read "a lembaga" as "a. lembaga" where a new list item can start."""
    result = []
    for previous, line in zip([";", *lines], lines, strict=False):  # a page can start with an item
        if re.search(r"[:;,](?: (?:dan|atau|dan/atau))?$", previous):
            line = LOST_DOT.sub(r"\1. ", line)
        result.append(line)
    return result


def native_lines(text: str) -> list[str]:
    """Drop the letterhead that the ministry added to the pages of a typed PDF."""
    lines: list[str] = []
    for line in (" ".join(line.split()) for line in text.splitlines()):
        for pattern, replacement in NATIVE_RULES:
            line = pattern.sub(replacement, line)
        if line and not NATIVE_FURNITURE.fullmatch(line):
            lines.append(line)
    return restore_dots(lines)


def body_lines(text: str) -> list[str]:
    """Drop the letterhead, page number, catchword, and serial number of a page."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    end = max(i for i, line in enumerate(lines) if re.match(r"\W*SK\s*No", line))
    lines = lines[:end]
    head = [i for i, line in enumerate(lines[:9]) if PAGE_NUMBER.fullmatch(line)]
    if head:
        lines = lines[head[-1] + 1 :]
    if lines and CATCHWORD.match(lines[-1]):
        lines.pop()
    return lines


def repair_paragraph_mark(match: re.Match[str]) -> str:
    """Read "(l)", "(S5)", and "(4" as the paragraph numbers they are."""
    digits = match[1].replace("S5", "5").translate(str.maketrans("lISZ", "1152"))
    return f"({digits})"


def repair_line(line: str) -> str:
    for pattern, replacement in RULES:
        line = pattern.sub(replacement, line)
    return PARAGRAPH_MARK.sub(repair_paragraph_mark, line).strip()


def repair_percent(match: re.Match[str]) -> str:
    """OCR reads "%" as "6", "0", or "76". The words that follow give the right number."""
    value = spelled_number(" ".join(match["words"].split()))
    if value is None or not match["figure"].startswith(str(value)):
        return match[0]
    return f"{value}%{match['gap']}{match['words']}"


def restore_semicolons(lines: list[str], embedded: str) -> list[str]:
    """OCR often reads ";" as "," or ":". Take ";" where the hidden text layer has it."""
    rows = [line.split() for line in lines]
    places = [(i, k) for i, row in enumerate(rows) for k in range(len(row))]
    theirs = embedded.split()
    matcher = SequenceMatcher(
        None,
        [rows[i][k].strip(",:;.()").lower() for i, k in places],
        [word.strip(",:;.()").lower() for word in theirs],
        autojunk=False,
    )
    for ours_at, theirs_at, size in matcher.get_matching_blocks():
        for offset in range(size):
            i, k = places[ours_at + offset]
            if theirs[theirs_at + offset].endswith(";") and rows[i][k][-1] in ",:":
                rows[i][k] = rows[i][k][:-1] + ";"
    return [" ".join(row) for row in rows]


def clean_page(reading: PageReading, corrections: Iterable[tuple[str, str]] = ()) -> list[str]:
    if reading.ocr:
        text = "\n".join(repair_line(line) for line in body_lines(reading.ocr))
        text = "\n".join(restore_dots(text.splitlines()))
        text = PERCENT.sub(repair_percent, text)
    else:
        text = "\n".join(native_lines(reading.embedded))
    for read, printed in corrections:
        if text.count(read) != 1:
            raise ValueError(f"page {reading.page}: {read!r} occurs {text.count(read)} times")
        text = text.replace(read, printed)
    if not reading.ocr:
        return text.splitlines()
    return restore_semicolons([line for line in text.splitlines() if line], reading.embedded)


def next_mark(mark: str) -> str:
    if mark.isdigit():
        return str(int(mark) + 1)
    if mark == "z":
        return "aa"
    return mark[:-1] + chr(ord(mark[-1]) + 1) if len(mark) == 1 else chr(ord(mark[0]) + 1) * 2


def possible_marks(read: str) -> list[str]:
    """List what a printed item mark can be, given how OCR read it."""
    mark = read.rstrip("-").lower()
    if mark in ("l", "1", "i", "il"):
        return ["1", "l", "i"]
    if mark in ("fl", "ff"):
        return ["f"]
    if len(mark) == 2 and mark[0] == mark[1] and mark.isalpha():
        return [mark, mark[0]]
    return [mark]


def end_item(text: str) -> str:
    """Items that are followed by another item end with ";", or "; dan" for the last but one."""
    return re.sub(r"[,:](?=(?: (?:dan|atau|dan/atau))?$)", ";", text)


def repair_items(lines: list[Line]) -> tuple[list[Line], list[Line]]:
    """Give list items their printed mark, using the order a, b, c or 1, 2, 3.

    Return the lines, and separately the ones that look like an item but fit no list.
    """
    repaired: list[Line] = []
    unclear: list[Line] = []
    expected: list[str] = []
    previous = ""
    for line in lines:
        if AMENDMENT.match(line.text):
            expected = []
            previous = line.text
            repaired.append(line)
            continue
        match = ITEM_MARK.match(line.text)
        if re.match(r"\(\d+\)\s|Pasal \d+$|Ayat \(\d+\)$", line.text):
            expected = []
        if match:
            marks = possible_marks(match["mark"])
            following = [mark for mark in reversed(expected) if mark in marks]
            opening = [mark for mark in marks if mark in ("a", "1")]
            if following and not (opening and previous.endswith(":")):
                mark = following[0]
                expected = expected[: expected.index(mark)]
                repaired[-1] = replace(repaired[-1], text=end_item(repaired[-1].text))
            elif opening:
                mark = opening[0]
            else:
                unclear.append(line)
                mark = ""
            if mark:
                expected.append(next_mark(mark))
                line = replace(line, text=f"{mark}. {line.text[match.end() :]}")
        repaired.append(line)
        previous = line.text
    return repaired, unclear


def clean_document(
    readings: list[PageReading], corrections: dict[int, list[tuple[str, str]]]
) -> tuple[list[Line], list[Line]]:
    lines = [
        Line(reading.page, text)
        for reading in readings
        for text in clean_page(reading, corrections.get(reading.page, ()))
    ]
    return repair_items(lines)
