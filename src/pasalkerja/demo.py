"""Build the public demo: the web page with stored answers, without a server.

uv run --env-file .env python -m pasalkerja.demo ask     ask the questions, store the answers
uv run python -m pasalkerja.demo build                   complete the page in web/dist-demo

The law changed on a few days only. Between two of them every date has the same rules, so one
answer holds for the whole period. A test checks that this is true.
"""

import argparse
import json
import re
import shutil
from pathlib import Path

from pydantic import BaseModel

from pasalkerja.answer.answer import Answerer
from pasalkerja.answer.evaluate import Remembering
from pasalkerja.answer.llm import Gemini
from pasalkerja.api import PAGE_HEADERS, WEB_DIR, AnswerOut, show
from pasalkerja.dates import UNCERTAIN
from pasalkerja.scan import Scans
from pasalkerja.search.engine import SearchEngine

DEMO = WEB_DIR.parent / "src" / "demo.json"
DEMO_DIR = WEB_DIR.parent / "dist-demo"
ADDRESS = "https://algibran18.github.io/pasalkerja/"
PREVIEW = WEB_DIR.parents[1] / "docs" / "images" / "ask.png"
PAGES = ("bandingkan", "evaluasi", "tentang")
# First day, last day, and the day that was asked. The two gaps, of three months each, had a law
# of their own. The page says that it has no answer for them.
PERIODS = [
    ("2003-03-25", "2020-11-01", "2019-07-01"),
    ("2021-02-02", "2022-12-29", "2021-06-01"),
    ("2023-03-31", "2024-10-30", "2024-03-10"),
    ("2024-10-31", "2026-10-27", "2025-06-15"),
    ("2026-10-28", None, "2026-12-26"),
]
# Only development questions and the examples. The locked questions stay unused.
QUESTIONS = [
    ("Lama kontrak", "Kontrak kerja paling lama berapa tahun, termasuk perpanjangannya?"),
    ("Pesangon pensiun", "Aku di-PHK karena masuk usia pensiun. Pesangonnya dikali berapa?"),
    ("Batas lembur", "Lembur paling banyak berapa jam sehari?"),
    ("Ijazah ditahan", "Ijazah asliku ditahan kantor sebagai jaminan. Memangnya boleh?"),
    ("Batas waktu THR", "THR paling telat dibayar berapa hari sebelum Lebaran?"),
    (
        "Percobaan karyawan kontrak",
        "Aku karyawan kontrak. Boleh nggak kantor pasang masa percobaan dulu?",
    ),
    (
        "Kontrak tanpa surat",
        "Aku dibilang karyawan kontrak, tapi nggak pernah dikasih surat kontrak. "
        "Statusku jadi apa?",
    ),
    ("Jam kerja", "Aku masuk Senin sampai Jumat. Normalnya kerja berapa jam sehari?"),
    ("Cuti tahunan", "Sudah setahun kerja, jatah liburku berapa hari?"),
    ("Libur haid", "Lagi datang bulan dan sakit banget. Boleh nggak masuk?"),
    ("Istri melahirkan", "Istriku mau lahiran. Aku sebagai suami dapat libur berapa hari?"),
    ("Gaji di bawah UMP", "Gajiku di bawah UMP, padahal perusahaannya besar. Boleh begitu?"),
    ("Mengundurkan diri", "Kalau mau resign, harus bilang berapa lama sebelumnya?"),
    ("Dipecat karena hamil", "Bosku mau memecat aku gara-gara hamil. Bisa?"),
    ("Masa percobaan", "Calon karyawan tetap paling lama dites berapa bulan?"),
    ("Hitung upah lembur", "Buat hitung upah lembur per jam, gaji sebulan dibagi berapa?"),
    ("Outsourcing", "Anak outsourcing ditaruh di lini produksi utama. Boleh?"),
    ("Lama magang", "Magang paling lama berapa bulan?"),
    (
        "Gaji saat sakit",
        "Aku sakit dan nggak bisa kerja sudah masuk bulan kelima. "
        "Gajiku harusnya masih dibayar berapa persen?",
    ),
]

# Found by reading every stored answer. A wrong answer stays visible, with a warning.
WARNINGS = {
    ("Outsourcing", "2021-02-02"): "Jawaban ini keliru. Kata “anak” dibaca sebagai pekerja anak, "
    "padahal maksudnya pekerja outsourcing.",
    ("Outsourcing", "2023-03-31"): "Jawaban ini kurang. Boleh atau tidaknya di lini produksi "
    "utama tidak dijawab.",
}


class Stored(BaseModel):
    start: str
    end: str | None
    warning: str = ""
    answer: AnswerOut


class Entry(BaseModel):
    label: str
    question: str
    answers: list[Stored]


def ask() -> None:
    answerer, scans = Answerer(SearchEngine(), Remembering(Gemini())), Scans()
    entries = []
    for label, question in QUESTIONS:
        answers = [
            Stored(
                start=start,
                end=end,
                warning=WARNINGS.get((label, start), ""),
                answer=show(answerer.answer(question, day), answerer.engine.records, scans),
            )
            for start, end, day in PERIODS
        ]
        entries.append(Entry(label=label, question=question, answers=answers).model_dump())
        print(label, flush=True)
    stored = {"note": UNCERTAIN, "entries": entries}
    DEMO.write_text(json.dumps(stored, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def build(web_dir: Path = DEMO_DIR) -> int:
    """Add what the server does otherwise: the page pictures, the addresses, and the policy."""
    index = web_dir / "index.html"
    # A page cannot forbid framing by itself, only a server can.
    policy = PAGE_HEADERS["Content-Security-Policy"].replace(" frame-ancestors 'none';", "")
    page = index.read_text(encoding="utf-8")
    tags = (
        f'<meta http-equiv="Content-Security-Policy" content="{policy}" />'
        f'<meta property="og:title" content="PasalKerja" />'
        f'<meta property="og:url" content="{ADDRESS}" />'
        f'<meta property="og:image" content="{ADDRESS}{PREVIEW.name}" />'
    )
    if tags not in page:
        page = page.replace("<title>", f"{tags}<title>", 1)
    shutil.copy(PREVIEW, web_dir)
    index.write_text(page, encoding="utf-8")
    for name in PAGES:
        (web_dir / name).mkdir(exist_ok=True)
        shutil.copy(index, web_dir / name / "index.html")
    scans = Scans()
    images = set(re.findall(r'"/pages/([\w-]+)/(\d+)\.webp"', DEMO.read_text(encoding="utf-8")))
    for source, number in sorted(images):
        path = web_dir / "pages" / source / f"{number}.webp"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(scans.draw(source, int(number)))
    return len(images)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the public demo.")
    parser.add_argument("step", choices=["ask", "build"])
    if parser.parse_args().step == "ask":
        ask()
    else:
        print(f"Added {build()} page pictures to {DEMO_DIR}")


if __name__ == "__main__":
    main()
