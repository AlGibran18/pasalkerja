"""Load the question sets in eval/."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

EVAL_DIR = Path(__file__).parents[3] / "eval"
LOCK_FILE = EVAL_DIR / "locked.sha256"
KINDS = {"direct": "Langsung", "time": "Sadar waktu", "combined": "Gabungan", "trap": "Jebakan"}
TRAP_REASONS = {
    "out_of_scope": "Bukan soal ketenagakerjaan",
    "not_in_corpus": "Diatur di peraturan lain",
    "false_premise": "Anggapannya salah",
    "not_determinable": "Tidak bisa dijawab dari peraturan",
}


@dataclass(frozen=True)
class Question:
    """A question and its key.

    Every group in `sources` is needed. Any record inside a group satisfies it.
    """

    id: str
    kind: str
    question: str
    date: str | None
    answer: str
    sources: list[list[str]]
    trap_reason: str | None

    @property
    def is_trap(self) -> bool:
        return self.kind == "trap"


def load_questions(name: str) -> list[Question]:
    """Load "dev" or "locked"."""
    text = (EVAL_DIR / f"{name}.jsonl").read_text(encoding="utf-8")
    return [Question(**json.loads(line)) for line in text.splitlines()]


def article_of(record_id: str) -> str:
    """Drop the paragraph: "uu-27-2026/pasal-82/ayat-2" becomes "uu-27-2026/pasal-82"."""
    return "/".join(record_id.split("/")[:2])


def locked_fingerprint() -> str:
    return hashlib.sha256((EVAL_DIR / "locked.jsonl").read_bytes()).hexdigest()


def check_lock() -> None:
    """Stop unless the locked questions are the ones that were approved."""
    if not LOCK_FILE.exists():
        raise ValueError("the locked questions have not been approved yet")
    if LOCK_FILE.read_text(encoding="utf-8").split()[0] != locked_fingerprint():
        raise ValueError("the locked questions changed after they were approved")
