"""Command line entry point."""

import argparse
from collections.abc import Sequence

from pasalkerja import __version__

DISCLAIMER = "PasalKerja is an information tool, not legal advice."


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="pasalkerja",
        description="Question answering over Indonesian labor law.",
        epilog=DISCLAIMER,
    )
    parser.add_argument("--version", action="version", version=f"pasalkerja {__version__}")
    parser.parse_args(argv)
    parser.print_help()
