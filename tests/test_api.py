import json
import logging
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY
from test_answer import DAY, LIMIT, QUOTE, Script

from pasalkerja.answer.answer import MAX_QUESTION, Answerer
from pasalkerja.answer.llm import LLMError
from pasalkerja.api import MAX_BODY, MINUTE_LIMIT, VISITOR_LIMIT, Limiter, Limits, create_app
from pasalkerja.search.engine import SearchEngine

QUESTION = "Kontrak paling lama berapa tahun?"
BODY = {"question": QUESTION, "date": DAY}


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture(scope="module")
def engine() -> SearchEngine:
    return SearchEngine()


@pytest.fixture
def script() -> Script:
    return Script(citations=[{"id": LIMIT, "quote": QUOTE}])


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def client(engine: SearchEngine, script: Script, clock: Clock) -> Iterator[TestClient]:
    with TestClient(create_app(lambda: Answerer(engine, script), Limits(clock))) as client:
        yield client


def count(name: str, **labels: str) -> float:
    return REGISTRY.get_sample_value(name, labels) or 0


def test_an_answer_carries_its_source(client: TestClient) -> None:
    before = count("pasalkerja_answers_total", outcome="answered")
    response = client.post("/ask", json=BODY)
    assert response.status_code == 200
    reply = response.json()
    assert reply["disclaimer"] == "Ini alat informasi, bukan nasihat hukum."
    [answer] = reply["answers"]
    assert (answer["date"], answer["refused"], answer["text"]) == (DAY, False, "Dua tahun.")
    [citation] = answer["citations"]
    assert citation["id"] == LIMIT
    assert (citation["article"], citation["paragraph"], citation["page"]) == ("82", 2, 37)
    assert QUOTE in citation["text"]
    assert count("pasalkerja_answers_total", outcome="answered") == before + 1
    assert citation["url"].startswith("https://jdih.kemnaker.go.id/")
    assert [paragraph["number"] for paragraph in citation["whole_article"]] == [1, 2, 3, 4]
    [scan] = citation["scans"]
    assert (scan["page"], bool(scan["boxes"])) == (37, True)
    picture = client.get(scan["image"])
    assert (picture.status_code, picture.headers["content-type"]) == (200, "image/webp")
    assert answer["checked"] == []


def test_a_refusal_shows_what_was_checked(client: TestClient, script: Script) -> None:
    script.data |= {"supported": False, "citations": []}
    [answer] = client.post("/ask", json=BODY).json()["answers"]
    assert answer["refused"]
    assert answer["citations"] == []
    assert len(answer["checked"]) == 8
    assert answer["checked"][0]["text"]


@pytest.mark.parametrize("path", ["uu-27-2026/999", "uu-27-2026/0", "perppu-2-2022/1", "x/1"])
def test_unknown_pages_are_not_found(client: TestClient, path: str) -> None:
    assert client.get(f"/pages/{path}.webp").status_code == 404


def test_the_web_page_is_served_with_a_strict_policy(tmp_path: Path) -> None:
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("1")
    (tmp_path / "index.html").write_text("<p>PasalKerja")
    with TestClient(create_app(lambda: None, web_dir=tmp_path)) as client:
        for path in ("/", "/bandingkan", "/evaluasi", "/tentang"):
            page = client.get(path)
            assert page.text == "<p>PasalKerja"
            assert "default-src 'self'" in page.headers["content-security-policy"]
        assert client.get("/assets/app.js").text == "1"
        assert client.get("/lain").status_code == 404


def test_the_api_works_without_the_web_page(tmp_path: Path) -> None:
    with TestClient(create_app(lambda: None, web_dir=tmp_path)) as client:
        assert client.get("/").status_code == 404
        assert client.get("/health").status_code == 200


def test_a_running_contract_gets_both_rules(client: TestClient) -> None:
    body = {"question": QUESTION, "date": "2025-03-03", "ongoing": True}
    reply = client.post("/ask", json=body).json()
    assert reply["note"].startswith("Belum pasti")
    assert len(reply["answers"]) == 2


def test_a_held_answer_is_counted_apart(client: TestClient, script: Script) -> None:
    script.data["citations"] = [{"id": "karangan pengguna", "quote": QUOTE}]
    before = count("pasalkerja_answers_total", outcome="held")
    [answer] = client.post("/ask", json=BODY).json()["answers"]
    assert answer["refused"]
    assert answer["text"].startswith("Jawaban ditahan")
    assert count("pasalkerja_answers_total", outcome="held") == before + 1


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"question": " ?! "},
        {"question": "a" * (MAX_QUESTION + 1)},
        {"question": QUESTION, "date": "2025-02-30"},
        {"question": QUESTION, "date": 5},
        {"question": QUESTION, "ongoing": True},
        {"question": QUESTION, "tanggal": DAY},
    ],
)
def test_wrong_requests_never_reach_the_model(
    client: TestClient, script: Script, body: dict[str, Any]
) -> None:
    assert client.post("/ask", json=body).status_code == 422
    assert script.messages == []


@pytest.mark.parametrize(
    ("content", "headers", "code"),
    [
        (b'{"question": "upah \\ud800"}', {}, 422),
        (b'{"question": "' + b"a" * MAX_BODY + b'"}', {}, 413),
        (b"", {"content-length": "-5"}, 413),
        (iter([b"{}"]), {}, 411),
    ],
    ids=["broken character", "too large", "negative length", "no length"],
)
def test_odd_bodies_are_refused(
    client: TestClient, script: Script, content: Any, headers: dict[str, str], code: int
) -> None:
    response = client.post("/ask", content=content, headers=headers)
    assert response.status_code == code
    assert len(response.content) < 1000
    assert script.messages == []


def test_a_wrong_request_is_not_sent_back(client: TestClient) -> None:
    response = client.post("/ask", json={"question": "Namaku Rahasia", "ongoing": True})
    assert response.status_code == 422
    assert "Rahasia" not in response.text


def test_the_log_and_metrics_hold_nothing_personal(
    client: TestClient, script: Script, caplog: pytest.LogCaptureFixture
) -> None:
    secret = "Namaku Rahasia Sekali, 08123456789"
    script.data["answer"] = secret
    script.data["citations"] = [{"id": secret, "quote": secret}]
    with caplog.at_level(logging.DEBUG, logger="pasalkerja.api"):
        client.post("/ask", json={"question": secret, "date": DAY})
    entries = [json.loads(line) for line in caplog.messages if line.startswith("{")]
    assert [entry["outcome"] for entry in entries] == ["held"]
    everything = caplog.text + client.get("/metrics").text
    assert not [word for word in ("Rahasia", "08123", "testclient") if word in everything]


def test_a_visitor_waits_after_too_many_questions(client: TestClient, clock: Clock) -> None:
    limit, period = VISITOR_LIMIT
    codes = [client.post("/ask", json=BODY).status_code for _ in range(limit + 1)]
    assert codes == [200] * limit + [429]
    response = client.post("/ask", json=BODY)
    assert int(response.headers["Retry-After"]) == period + 1
    clock.now = period
    assert client.post("/ask", json=BODY).status_code == 200


def test_all_visitors_share_the_quota_of_the_model() -> None:
    limits = Limits(Clock())
    assert [limits.take(f"visitor {n}", 1) for n in range(MINUTE_LIMIT[0])] == [None] * 7
    blocked = limits.take("another visitor", 1)
    assert blocked is not None and blocked[0] == "minute"


def test_the_wait_is_long_enough_for_two_answers() -> None:
    clock = Clock()
    limiter = Limiter(3, 60, clock)
    for clock.now in (0, 10, 20):
        limiter.spend("a", 1)
    assert limiter.wait("a", 1) == 40
    assert limiter.wait("a", 2) == 50
    clock.now = 100
    assert limiter.wait("a", 3) == 0
    assert limiter.used == {}  # old addresses are forgotten


def test_a_failing_model_gives_a_plain_message(
    client: TestClient, script: Script, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_: object) -> None:
        raise LLMError("the model answered with HTTP 503")

    monkeypatch.setattr(script, "ask", fail)
    before = count("pasalkerja_answers_total", outcome="error")
    response = client.post("/ask", json=BODY)
    assert (response.status_code, response.json()["detail"][:12]) == (503, "Model sedang")
    assert count("pasalkerja_answers_total", outcome="error") == before + 1


def test_the_service_starts_without_a_key() -> None:
    with TestClient(create_app(lambda: None)) as client:
        assert client.get("/health").json()["can_answer"] is False
        assert client.post("/ask", json=BODY).status_code == 503
