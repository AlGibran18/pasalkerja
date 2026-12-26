"""Constitutional Court rulings that changed what a paragraph means, but not its text."""

import json
from dataclasses import dataclass
from functools import cache

from pasalkerja.sources import RAW_DIR

RULINGS_FILE = RAW_DIR.parent / "rulings.json"


@dataclass(frozen=True)
class Ruling:
    record: str
    clause: int
    page: int
    meaning: str
    name: str
    effective_from: str
    url: str


@cache
def load_rulings() -> dict[str, Ruling]:
    """Return the rulings by record id."""
    data = json.loads(RULINGS_FILE.read_text(encoding="utf-8"))
    return {
        entry["record"]: Ruling(
            **entry, name=data["ruling"], effective_from=data["effective_from"], url=data["url"]
        )
        for entry in data["meanings"]
    }
