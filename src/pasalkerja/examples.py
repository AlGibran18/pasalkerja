"""Ask the example questions of the web page once, and store the answers.

The page shows them at once, without using up the quota:
    uv run --env-file .env python -m pasalkerja.examples
"""

import json
from pathlib import Path

from pydantic import BaseModel

from pasalkerja.answer.answer import Answerer
from pasalkerja.answer.evaluate import Remembering
from pasalkerja.answer.llm import Gemini
from pasalkerja.api import AnswerOut, show
from pasalkerja.scan import Scans
from pasalkerja.search.engine import SearchEngine

EXAMPLES = Path(__file__).parents[2] / "web" / "src" / "examples.json"
# Every date is written out, so a stored answer stays true when the law changes.
QUESTIONS = [
    (
        "Lama kontrak",
        "Kontrak kerja paling lama berapa tahun, termasuk perpanjangannya?",
        ["2025-03-03", "2026-12-26"],
    ),
    (
        "Pesangon pensiun",
        "Aku di-PHK karena masuk usia pensiun. Pesangonnya dikali berapa?",
        ["2025-06-15", "2026-12-26"],
    ),
    ("Batas lembur", "Lembur paling banyak berapa jam sehari?", ["2019-07-01", "2026-12-26"]),
    (
        "Ijazah ditahan",
        "Ijazah asliku ditahan kantor sebagai jaminan. Memangnya boleh?",
        ["2026-12-26"],
    ),
    (
        "Batas waktu THR",
        "THR paling telat dibayar berapa hari sebelum Lebaran?",
        ["2026-12-26"],
    ),
]


class Example(BaseModel):
    label: str
    question: str
    answers: list[AnswerOut]


def main() -> None:
    answerer, scans = Answerer(SearchEngine(), Remembering(Gemini())), Scans()
    examples = []
    for label, question, days in QUESTIONS:
        answers = [
            show(answerer.answer(question, day), answerer.engine.records, scans) for day in days
        ]
        examples.append(Example(label=label, question=question, answers=answers).model_dump())
    EXAMPLES.parent.mkdir(parents=True, exist_ok=True)
    EXAMPLES.write_text(json.dumps(examples, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"Stored {len(examples)} examples in {EXAMPLES}")


if __name__ == "__main__":
    main()
