"""Command line entry point."""

import argparse
from collections.abc import Sequence

from pasalkerja import __version__

DISCLAIMER = "PasalKerja is an information tool, not legal advice."


def search(question: str) -> None:
    from pasalkerja.search.engine import SearchEngine  # slow to import

    for number, hit in enumerate(SearchEngine().search(question), 1):
        record = hit.record
        paragraph = f" ayat ({record.paragraph})" if record.paragraph else ""
        place = f"{record.regulation} Pasal {record.article}{paragraph}"
        print(f"{number}. {place}, halaman {record.source_page}\n{record.text}\n")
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
    options = parser.parse_args(argv)
    if options.command == "search":
        search(options.question)
    else:
        parser.print_help()
