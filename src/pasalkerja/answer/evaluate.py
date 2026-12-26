"""Answer the development questions and save every answer for review.

uv run --env-file .env python -m pasalkerja.answer.evaluate

This makes two requests to the model per question, at the pace of the free tier. Replies are kept
in build/replies, so an unchanged request is not sent twice. The locked questions are not used.
"""

import argparse
import hashlib
import json
import time
from dataclasses import asdict
from pathlib import Path
from statistics import mean, median
from typing import Any

from pasalkerja.answer import llm
from pasalkerja.answer.answer import Answer, Answerer
from pasalkerja.evaluation.questions import EVAL_DIR, load_questions
from pasalkerja.evaluation.score import TOP, Result, report
from pasalkerja.search.compare import TODAY
from pasalkerja.search.engine import SearchEngine

REPORT = EVAL_DIR / "results" / "answers.jsonl"
REPLIES = EVAL_DIR.parent / "build" / "replies"
INTERVAL = 4.2  # seconds between requests; the free tier allows about 15 a minute
# What the same tokens would cost without the free tier, in dollars per million.
INPUT_PRICE, OUTPUT_PRICE = 0.30, 2.50


class Remembering:
    """Pass requests on at a steady pace, and remember the replies."""

    def __init__(self, model: llm.LLM, folder: Path = REPLIES, interval: float = INTERVAL) -> None:
        self.model, self.folder, self.interval = model, folder, interval
        self.last = -interval

    def ask(self, instructions: str, message: str, schema: dict[str, Any]) -> llm.Reply:
        request = json.dumps([llm.MODEL, llm.EFFORT, instructions, message, schema])
        path = self.folder / f"{hashlib.sha256(request.encode()).hexdigest()[:24]}.json"
        if path.exists():
            return llm.Reply(**json.loads(path.read_text(encoding="utf-8")))
        time.sleep(max(0.0, self.last + self.interval - time.monotonic()))
        self.last = time.monotonic()
        reply = self.model.ask(instructions, message, schema)
        self.folder.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(reply), ensure_ascii=False), encoding="utf-8")
        return reply


def result_of(question_id: str, answer: Answer) -> Result:
    cited = dict.fromkeys(citation.record.id for citation in answer.citations)
    retrieved = [hit.record.id for hit in answer.hits[:TOP]]
    return Result(question_id, retrieved, list(cited), answer.refused)


def line(result: Result, answer: Answer) -> str:
    row = asdict(result) | {
        "text": answer.text,
        "quotes": [citation.quote for citation in answer.citations],
    }
    return json.dumps(row, ensure_ascii=False) + "\n"


def usage(answers: list[Answer]) -> str:
    tokens_in = mean(answer.input_tokens for answer in answers)
    tokens_out = mean(answer.output_tokens for answer in answers)
    cost = (tokens_in * INPUT_PRICE + tokens_out * OUTPUT_PRICE) / 1_000_000
    seconds = [answer.seconds for answer in answers]
    return (
        f"Tokens per question: {tokens_in:.0f} in, {tokens_out:.0f} out\n"
        f"Cost per question: $0 on the free tier, ${cost:.4f} without it\n"
        f"Seconds for the model: median {median(seconds):.1f}, slowest {max(seconds):.1f}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Answer the development questions.")
    parser.add_argument("--output", type=Path, default=REPORT)
    options = parser.parse_args()
    questions = load_questions("dev")
    answerer = Answerer(SearchEngine(), Remembering(llm.Gemini()))
    answers = []
    for question in questions:
        answers.append(answerer.answer(question.question, question.date or TODAY))
        print(".", end="", flush=True)
    results = [result_of(q.id, answer) for q, answer in zip(questions, answers, strict=True)]
    text = "".join(line(*pair) for pair in zip(results, answers, strict=True))
    options.output.write_text(text, encoding="utf-8")
    print(f"\n{report(questions, results)}\n\n{usage(answers)}")


if __name__ == "__main__":
    main()
