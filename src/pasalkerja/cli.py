"""Command line entry point."""

import argparse
from collections.abc import Sequence
from typing import TYPE_CHECKING

from pasalkerja import __version__
from pasalkerja.dates import days_to_show, valid_day

if TYPE_CHECKING:
    from pasalkerja.corpus.build import Record

DISCLAIMER = "PasalKerja is an information tool, not legal advice."
NOTHING = "Tidak ada. Peraturan tertua di sini adalah UU 13/2003, sejak 25 Maret 2003."


def day_argument(text: str) -> str:
    try:
        return valid_day(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def choose_days(day: str | None, ongoing: bool) -> list[str]:
    days, note = days_to_show(day, ongoing)
    if note:
        print(f"{note}\n")
    return days


def place_of(record: "Record") -> str:
    paragraph = f" ayat ({record.paragraph})" if record.paragraph else ""
    return (
        f"{record.regulation} Pasal {record.article}{paragraph}, halaman PDF {record.source_page}"
    )


def show_notes(notes: list[str]) -> str:
    return "".join(f"\nCatatan: {note}" for note in notes)


def search(question: str, day: str | None, ongoing: bool) -> None:
    from pasalkerja.search.engine import SearchEngine

    days = choose_days(day, ongoing)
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
        days = choose_days(day, ongoing)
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
        type=day_argument,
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
    web = commands.add_parser("serve", help="start the web API")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8000)
    add_question(find)
    add_question(reply)
    options = parser.parse_args(argv)
    if options.command is None:
        parser.print_help()
        return
    if options.command == "serve":
        from pasalkerja.api import serve

        serve(options.host, options.port)
        return
    chosen = find if options.command == "search" else reply
    if options.ongoing and not options.date:
        chosen.error("--ongoing needs --date")
    if not any(character.isalnum() for character in options.question):
        chosen.error("the question is empty")
    run = search if options.command == "search" else ask
    run(options.question, options.date, options.ongoing)
