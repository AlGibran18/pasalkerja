"""Write a page that shows every question beside the law it relies on.

uv run python -m pasalkerja.evaluation.review
"""

import json
from html import escape
from pathlib import Path

from pasalkerja.corpus.build import load_records
from pasalkerja.evaluation.questions import (
    EVAL_DIR,
    KINDS,
    TRAP_REASONS,
    Question,
    load_questions,
)
from pasalkerja.sources import load_sources

PAGE = Path(__file__).with_name("review.html")
OUTPUT = EVAL_DIR.parent / "build" / "review.html"
SETS = {"dev": "Pengembangan", "locked": "Terkunci"}


def load_law() -> dict[str, dict[str, str]]:
    """Return the text and origin of every record the key can point to."""
    law = {
        record.id: {
            "text": record.text,
            "name": record.regulation,
            "link": f"{source.url}#page={record.source_page}",
            "page": str(record.source_page),
            "note": source.status_note or "",
        }
        for source in load_sources()
        for record in load_records(source.id)
    }
    for line in (EVAL_DIR / "older_laws.jsonl").read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        law[item["id"]] = {
            "text": item["text"],
            "name": item["regulation"],
            "link": f"{item['url']}#page={item['page']}",
            "page": str(item["page"]),
            "note": item["note"] or "",
        }
    return law


def place(record_id: str) -> str:
    """Turn "uu-27-2026/pasal-82/ayat-2" into "Pasal 82 ayat (2)"."""
    _, article, *paragraph = record_id.split("/")
    text = article.replace("pasal-", "Pasal ")
    return text + (f" ayat ({paragraph[0].removeprefix('ayat-')})" if paragraph else "")


def show_source(record_id: str, law: dict[str, dict[str, str]]) -> str:
    item = law[record_id]
    note = f'<p class="note">{escape(item["note"])}</p>' if item["note"] else ""
    return (
        f"<details><summary>{item['name']} {place(record_id)}</summary>"
        f'<p class="law">{escape(item["text"])}</p>{note}'
        f'<p><a href="{escape(item["link"])}">PDF resmi, halaman {item["page"]}</a></p></details>'
    )


def show_question(question: Question, set_name: str, law: dict[str, dict[str, str]]) -> str:
    groups = [
        "".join(show_source(record_id, law) for record_id in group) for group in question.sources
    ]
    if question.trap_reason:
        law_html = f"<p>{TRAP_REASONS[question.trap_reason]}</p>"
    elif len(groups) > 1:
        law_html = "".join(f"<h3>Bagian {n}</h3>{html}" for n, html in enumerate(groups, 1))
    else:
        law_html = groups[0]
    date = f" · tanggal kejadian {question.date}" if question.date else ""
    return (
        f'<article id="{question.id}" data-set="{set_name}" data-kind="{question.kind}">'
        f'<p class="meta">{question.id} · {SETS[set_name]} · {KINDS[question.kind]}{date}</p>'
        f"<h2>{escape(question.question)}</h2>"
        f'<div class="columns"><div><h3>Kunci jawaban</h3><p>{escape(question.answer)}</p>'
        f'<label for="note-{question.id}">Perubahan, bila ada</label>'
        f'<textarea id="note-{question.id}" rows="2"></textarea></div>'
        f"<div><h3>Dasar</h3>{law_html}</div></div></article>"
    )


def build_page() -> str:
    law = load_law()
    questions = "".join(
        show_question(question, name, law) for name in SETS for question in load_questions(name)
    )
    return PAGE.read_text(encoding="utf-8").replace("<!-- questions -->", questions)


def main() -> None:
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(build_page(), encoding="utf-8")
    print(OUTPUT)


if __name__ == "__main__":
    main()
