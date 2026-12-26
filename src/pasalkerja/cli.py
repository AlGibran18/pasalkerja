"""Command line entry point."""

import argparse
from collections.abc import Sequence
from datetime import date

from pasalkerja import __version__

DISCLAIMER = "PasalKerja is an information tool, not legal advice."
UNCERTAIN = (
    "Belum pasti: kejadiannya dimulai sebelum UU 27/2026 berlaku dan masih berjalan. "
    "UU 27/2026 tidak mengatur peralihannya, jadi kedua aturan ditampilkan."
)


def valid_day(text: str) -> str:
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        message = f"{text!r} is not a date like 2025-03-31"
        raise argparse.ArgumentTypeError(message) from None


def search(question: str, day: str | None, ongoing: bool) -> None:
    from pasalkerja.search.engine import NEW_LAW_FROM, SearchEngine  # slow to import

    today = date.today().isoformat()
    days = [day or today]
    if day is None:
        print(f"Tanpa tanggal kejadian, dipakai aturan hari ini ({today}).\n")
    elif ongoing and day < NEW_LAW_FROM <= today:
        print(f"{UNCERTAIN}\n")
        days.append(today)
    elif day > today:
        print("Tanggalnya belum tiba. Aturan di bawah masih bisa berubah sebelum hari itu.\n")
    engine = SearchEngine()
    for shown in days:
        hits = engine.search(question, shown)
        print(f"== Aturan yang berlaku pada {shown} ==\n")
        if not hits:
            print("Tidak ada. Peraturan tertua di sini adalah UU 13/2003, sejak 25 Maret 2003.\n")
        for number, hit in enumerate(hits, 1):
            record = hit.record
            paragraph = f" ayat ({record.paragraph})" if record.paragraph else ""
            place = f"{record.regulation} Pasal {record.article}{paragraph}"
            notes = "".join(f"\nCatatan: {note}" for note in hit.notes)
            print(f"{number}. {place}, halaman PDF {record.source_page}\n{record.text}{notes}\n")
    print(DISCLAIMER)


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="pasalkerja",
        description="Question answering over Indonesian labor law.",
        epilog=DISCLAIMER,
    )
    parser.add_argument("--version", action="version", version=f"pasalkerja {__version__}")
    commands = parser.add_subparsers(dest="command")
    find = commands.add_parser("search", help="show the five articles closest to a question")
    find.add_argument("question")
    find.add_argument(
        "--date",
        type=valid_day,
        metavar="YYYY-MM-DD",
        help="day of the event, such as the day a contract was made; today when left out",
    )
    find.add_argument(
        "--ongoing",
        action="store_true",
        help="the event started on --date and still goes on, such as a running contract",
    )
    options = parser.parse_args(argv)
    if options.command == "search":
        if options.ongoing and not options.date:
            find.error("--ongoing needs --date")
        if not any(character.isalnum() for character in options.question):
            find.error("the question is empty")
        search(options.question, options.date, options.ongoing)
    else:
        parser.print_help()
