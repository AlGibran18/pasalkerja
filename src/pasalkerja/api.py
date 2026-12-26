"""The web API.

It keeps no question, answer, or address: not in the log, not in the metrics, and not on disk.
"""

import json
import logging
import sys
import time
from collections import deque
from collections.abc import AsyncIterator, Awaitable, Callable, Sequence
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock
from typing import Annotated

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from pasalkerja import __version__
from pasalkerja.answer.answer import MAX_QUESTION, Answer, Answerer
from pasalkerja.answer.llm import Gemini, LLMError, price
from pasalkerja.corpus.build import Record
from pasalkerja.dates import days_to_show, valid_day
from pasalkerja.scan import Box, Scans
from pasalkerja.search.engine import SearchEngine, in_force

DISCLAIMER = "Ini alat informasi, bukan nasihat hukum."
WEB_DIR = Path(__file__).parents[2] / "web" / "dist"
# The pages load nothing from other sites, and other sites cannot frame them.
PAGE_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    "Cache-Control": "no-cache",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
}
MINUTE, DAY = 60, 24 * 60 * 60
# One answer makes two requests to the model. The free tier allows 15 requests a minute. Its daily
# limit is not published; others report about 500.
VISITOR_LIMIT = 5, MINUTE
MINUTE_LIMIT = 7, MINUTE
DAILY_LIMIT = 200, DAY

MAX_BODY = 16_000  # bytes; room for 1,000 characters, also when they are escaped

log = logging.getLogger("pasalkerja.api")

ANSWERS = Counter("pasalkerja_answers", "Answers by outcome", ["outcome"])
SECONDS = Histogram(
    "pasalkerja_answer_seconds",
    "Time to answer, including the wait when the model is busy",
    buckets=(1, 2, 4, 6, 8, 10, 15, 20, 30, 60, 120),
)
TOKENS = Counter("pasalkerja_tokens", "Tokens used by the model", ["direction"])
COST = Counter("pasalkerja_list_price_dollars", "What the tokens would cost without the free tier")
LIMITED = Counter("pasalkerja_limited", "Questions turned away by a limit", ["limit"])
for outcome in ("answered", "refused", "held", "error"):
    ANSWERS.labels(outcome)
for limit in ("visitor", "minute", "day"):
    LIMITED.labels(limit)


def readable(text: str) -> str:
    try:
        text.encode()
    except UnicodeEncodeError:
        raise ValueError("the question holds a broken character") from None
    if not any(character.isalnum() for character in text):
        raise ValueError("the question is empty")
    return text


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: Annotated[str, Field(max_length=MAX_QUESTION), AfterValidator(readable)]
    date: Annotated[str, AfterValidator(valid_day)] | None = Field(
        None, description="Day of the event, as YYYY-MM-DD; today when left out"
    )
    ongoing: bool = Field(False, description="The event started on `date` and still goes on")

    @model_validator(mode="after")
    def ongoing_needs_a_date(self) -> "Question":
        if self.ongoing and self.date is None:
            raise ValueError("ongoing needs a date")
        return self


class ParagraphOut(BaseModel):
    number: int | None
    text: str


class ScanOut(BaseModel):
    page: int
    image: str
    boxes: list[Box] = Field(
        description="Left, top, right, and bottom of each line of the quote, in percent"
    )


class ProvisionOut(BaseModel):
    regulation: str
    article: str
    paragraph: int | None
    text: str


class CitationOut(BaseModel):
    id: str
    regulation: str
    article: str
    paragraph: int | None
    page: int = Field(description="Page of the official PDF")
    quote: str
    text: str = Field(description="The whole paragraph")
    notes: list[str]
    url: str = Field(description="The official PDF")
    whole_article: list[ParagraphOut] = Field(description="The article as it was on the date")
    scans: list[ScanOut] = Field(description="Pages of the PDF; empty when it is not stored here")


class AnswerOut(BaseModel):
    date: str
    refused: bool
    text: str
    citations: list[CitationOut]
    checked: list[ProvisionOut] = Field(description="What was read before a refusal")


class Reply(BaseModel):
    note: str
    answers: list[AnswerOut]
    disclaimer: str = DISCLAIMER


class Limiter:
    """Allow a number of answers per period for each key. Addresses are forgotten after it."""

    def __init__(self, limit: int, period: float, clock: Callable[[], float]) -> None:
        self.limit, self.period, self.clock = limit, period, clock
        self.used: dict[str, deque[float]] = {}

    def wait(self, key: str, cost: int) -> float:
        """Return how many seconds until `cost` more answers are allowed, or 0."""
        now = self.clock()
        for name, times in list(self.used.items()):
            while times and times[0] <= now - self.period:
                times.popleft()
            if not times:
                del self.used[name]
        times = self.used.get(key, deque())
        excess = len(times) + cost - self.limit
        return times[excess - 1] + self.period - now if excess > 0 else 0

    def spend(self, key: str, cost: int) -> None:
        self.used.setdefault(key, deque()).extend([self.clock()] * cost)


class Limits:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self.lock = Lock()
        self.visitor = Limiter(*VISITOR_LIMIT, clock)
        self.minute = Limiter(*MINUTE_LIMIT, clock)
        self.day = Limiter(*DAILY_LIMIT, clock)

    def take(self, visitor: str, cost: int) -> tuple[str, float] | None:
        """Reserve the answers, or return the limit that is in the way and the wait."""
        checks = [
            ("visitor", self.visitor, visitor),
            ("minute", self.minute, ""),
            ("day", self.day, ""),
        ]
        with self.lock:
            for name, limiter, key in checks:
                if wait := limiter.wait(key, cost):
                    return name, wait
            for _, limiter, key in checks:
                limiter.spend(key, cost)
        return None


def outcome_of(answer: Answer) -> str:
    if answer.problem:
        return "held"
    return "refused" if answer.refused else "answered"


def scans_of(record: Record, quote: str, scans: Scans) -> list[ScanOut]:
    source = record.id.split("/")[0]
    if not scans.has(source, record.source_page):
        return []
    places = [(mark.page, mark.boxes) for mark in scans.find(record, quote)]
    # A page without marks is better than none.
    places = places or [(record.source_page, [])]
    return [
        ScanOut(page=page, image=f"/pages/{source}/{page}.webp", boxes=boxes)
        for page, boxes in places
    ]


def show(answer: Answer, records: Sequence[Record], scans: Scans) -> AnswerOut:
    def article(cited: Record) -> list[ParagraphOut]:
        return [
            ParagraphOut(number=record.paragraph, text=record.text)
            for record in records
            if (record.regulation, record.article) == (cited.regulation, cited.article)
            and in_force(record, answer.day)
        ]

    return AnswerOut(
        date=answer.day,
        refused=answer.refused,
        text=answer.text,
        citations=[
            CitationOut(
                id=citation.record.id,
                regulation=citation.record.regulation,
                article=citation.record.article,
                paragraph=citation.record.paragraph,
                page=citation.record.source_page,
                quote=citation.quote,
                text=citation.record.text,
                notes=citation.notes,
                url=scans.urls[citation.record.regulation],
                whole_article=article(citation.record),
                scans=scans_of(citation.record, citation.quote, scans),
            )
            for citation in answer.citations
        ],
        checked=[
            ProvisionOut(
                regulation=hit.record.regulation,
                article=hit.record.article,
                paragraph=hit.record.paragraph,
                text=hit.record.text,
            )
            for hit in answer.hits
            if answer.refused
        ],
    )


def record(outcome: str, seconds: float, answer: Answer | None = None) -> None:
    """Count one answer, and log it without anything the visitor wrote."""
    tokens = (answer.input_tokens, answer.output_tokens) if answer else (0, 0)
    ANSWERS.labels(outcome).inc()
    SECONDS.observe(seconds)
    TOKENS.labels("input").inc(tokens[0])
    TOKENS.labels("output").inc(tokens[1])
    COST.inc(price(*tokens))
    entry = {
        "event": "answer",
        "outcome": outcome,
        "seconds": round(seconds, 1),
        "input_tokens": tokens[0],
        "output_tokens": tokens[1],
    }
    if answer and answer.problem:
        entry["problem"] = answer.problem
    log.info(json.dumps(entry))


def default_answerer() -> Answerer | None:
    """Load everything before the first visitor. Without a key, the service still starts."""
    engine = SearchEngine()
    _ = engine.semantic
    try:
        return Answerer(engine, Gemini())
    except LLMError as error:
        log.warning(json.dumps({"event": "no_model", "problem": str(error)}))
        return None


def create_app(
    load: Callable[[], Answerer | None] = default_answerer,
    limits: Limits | None = None,
    web_dir: Path = WEB_DIR,
) -> FastAPI:
    limits = limits or Limits()
    scans = Scans()
    loaded: list[Answerer | None] = []

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        loaded[:] = [load()]
        yield

    app = FastAPI(
        title="PasalKerja",
        version=__version__,
        description="Answers about Indonesian labor law, with quotes. Not legal advice.",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def limit_body(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        size = request.headers.get("content-length", "0")
        if "transfer-encoding" in request.headers:
            return JSONResponse({"detail": "Panjang isi harus disebutkan."}, 411)
        if not size.isdecimal() or int(size) > MAX_BODY:
            return JSONResponse({"detail": "Permintaan terlalu besar."}, 413)
        return await call_next(request)

    @app.exception_handler(RequestValidationError)
    async def explain(_: Request, error: RequestValidationError) -> JSONResponse:
        """Say what is wrong without sending the input back."""
        problems = [{"loc": item["loc"], "msg": item["msg"]} for item in error.errors()]
        return JSONResponse({"detail": problems}, 422)

    @app.get("/health")
    def health() -> dict[str, str | bool]:
        return {"status": "ok", "version": __version__, "can_answer": loaded[0] is not None}

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> Response:
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @app.post("/ask")
    def ask(body: Question, request: Request) -> Reply:
        answerer = loaded[0]
        if answerer is None:
            raise HTTPException(503, "Kunci model belum dipasang, jadi belum bisa menjawab.")
        days, note = days_to_show(body.date, body.ongoing)
        visitor = request.client.host if request.client else ""
        if blocked := limits.take(visitor, len(days)):
            name, wait = blocked
            LIMITED.labels(name).inc()
            raise HTTPException(
                429,
                "Jatah pertanyaan sedang habis. Coba lagi nanti.",
                headers={"Retry-After": str(int(wait) + 1)},
            )
        answers = []
        for day in days:
            start = time.perf_counter()
            try:
                answer = answerer.answer(body.question, day)
            except LLMError as error:
                record("error", time.perf_counter() - start)
                log.warning(json.dumps({"event": "model_failed", "problem": str(error)}))
                raise HTTPException(503, "Model sedang sibuk. Coba lagi sebentar lagi.") from None
            record(outcome_of(answer), time.perf_counter() - start, answer)
            answers.append(show(answer, answerer.engine.records, scans))
        return Reply(note=note, answers=answers)

    @app.get("/pages/{source}/{page}.webp", response_class=Response)
    def page_picture(source: str, page: int) -> Response:
        """Return a page of an official PDF as a picture."""
        if not scans.has(source, page):
            raise HTTPException(404, "Halaman tidak ditemukan.")
        headers = {"Cache-Control": "public, max-age=86400"}
        return Response(scans.image(source, page), media_type="image/webp", headers=headers)

    if (web_dir / "index.html").exists():

        @app.get("/", include_in_schema=False)
        @app.get("/bandingkan", include_in_schema=False)
        @app.get("/evaluasi", include_in_schema=False)
        @app.get("/tentang", include_in_schema=False)
        def web_page() -> FileResponse:
            return FileResponse(web_dir / "index.html", headers=PAGE_HEADERS)

        app.mount("/assets", StaticFiles(directory=web_dir / "assets"))

    return app


def serve(host: str, port: int) -> None:
    logging.basicConfig(stream=sys.stdout, format="%(message)s", level=logging.WARNING)
    log.setLevel(logging.INFO)
    # The access log of uvicorn holds addresses, so it stays off.
    uvicorn.run(create_app(), host=host, port=port, access_log=False)
