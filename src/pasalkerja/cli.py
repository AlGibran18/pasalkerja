"""Command line entry point."""

import argparse
from collections.abc import Sequence
from datetime import date
from typing import TYPE_CHECKING

from pasalkerja import __version__

if TYPE_CHECKING:
    from pasalkerja.corpus.build import Record

DISCLAIMER = "PasalKerja is an information tool, not legal advice."
UNCERTAIN = (
    "Belum pasti: kejadiannya dimulai sebelum UU 27/2026 berlaku dan masih berjalan. "
    "UU 27/2026 tidak mengatur peralihannya, jadi kedua aturan ditampilkan."
)
NOTHING = "Tidak ada. Peraturan tertua di sini adalah UU 13/2003, sejak 25 Maret 2003."


def valid_day(text: str) -> str:
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        message = f"{text!r} is not a date like 2025-03-31"
        raise argparse.ArgumentTypeError(message) from None


def days_to_show(day: str | None, ongoing: bool) -> list[str]:
    """Return the dates whose rules matter, and tell the reader why."""
    from pasalkerja.search.engine import NEW_LAW_FROM  # slow to import

    today = date.today().isoformat()
    if day is None:
        print(f"Tanpa tanggal kejadian, dipakai aturan hari ini ({today}).\n")
        return [today]
    if day > today:
        print("Tanggalnya belum tiba. Aturan di bawah masih bisa berubah sebelum hari itu.\n")
    elif ongoing and day < NEW_LAW_FROM <= today:
        print(f"{UNCERTAIN}\n")
        return [day, today]
    return [day]


def place_of(record: "Record") -> str:
    paragraph = f" ayat ({record.paragraph})" if record.paragraph else ""
    return (
        f"{record.regulation} Pasal {record.article}{paragraph}, halaman PDF {record.source_page}"
    )


def show_notes(notes: list[str]) -> str:
    return "".join(f"\nCatatan: {note}" for note in notes)


def search(question: str, day: str | None, ongoing: bool) -> None:
    from pasalkerja.search.engine import SearchEngine

    days = days_to_show(day, ongoing)
    engine = SearchEngine()
    for shown in days:
        hits = engine.search(question, shown)
        print(f"== Aturan yang berlaku pada {shown} ==\n")
        if not hits:
            print(f"{NOTHING}\n")
        for number, hit in enumerate(hits, 1):
            print(f"{number}. {place_of(hit.record)}\n{hit.record.text}{show_notes(hit.notes)}\n")
    print(DISCLAIMER)


def ask(question: str, day: str | None, ongoing: bool) -> None:
    from pasalkerja.answer.answer import Answerer
    from pasalkerja.answer.llm import Gemini, LLMError
    from pasalkerja.search.engine import SearchEngine

    try:
        model = Gemini()
        days = days_to_show(day, ongoing)
        answerer = Answerer(SearchEngine(), model)
        for shown in days:
            answer = answerer.answer(question, shown)
            print(f"== Menurut aturan pada {shown} ==\n")
            print(f"{'Tidak bisa dijawab. ' if answer.refused else ''}{answer.text}\n")
            for number, citation in enumerate(answer.citations, 1):
                notes = show_notes(citation.notes)
                print(f'[{number}] {place_of(citation.record)}\n"{citation.quote}"{notes}\n')
    except (LLMError, ValueError) as error:
        raise SystemExit(f"pasalkerja: {error}") from None
    print(DISCLAIMER)


def add_question(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("question")
    parser.add_argument(
        "--date",
        type=valid_day,
        metavar="YYYY-MM-DD",
        help="day of the event, such as the day a contract was made; today when left out",
    )
    parser.add_argument(
        "--ongoing",
        action="store_true",
        help="the event started on --date and still goes on, such as a running contract",
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="pasalkerja",
        description="Question answering over Indonesian labor law.",
        epilog=DISCLAIMER,
    )
    parser.add_argument("--version", action="version", version=f"pasalkerja {__version__}")
    commands = parser.add_subparsers(dest="command")
    find = commands.add_parser("search", help="show the five articles closest to a question")
    reply = commands.add_parser("ask", help="answer a question with quotes from the law")
    add_question(find)
    add_question(reply)
    options = parser.parse_args(argv)
    if options.command is None:
        parser.print_help()
        return
    chosen = find if options.command == "search" else reply
    if options.ongoing and not options.date:
        chosen.error("--ongoing needs --date")
    if not any(character.isalnum() for character in options.question):
        chosen.error("the question is empty")
    run = search if options.command == "search" else ask
    run(options.question, options.date, options.ongoing)
