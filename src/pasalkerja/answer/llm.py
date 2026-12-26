"""The one place that talks to a language model, so another one is easy to put in."""

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

# Google's endpoint in the format of OpenAI. Many providers accept the same format.
URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODEL = "gemini-3.5-flash-lite"
KEY = "GEMINI_API_KEY"
EFFORT = "medium"
ATTEMPTS = 5
TIMEOUT = 30  # seconds for one request
PATIENCE = 60  # seconds after which no new attempt starts
TOO_MANY = 429
BUSY = {TOO_MANY, 500, 502, 503, 504}

# What tokens would cost without the free tier, in dollars per million.
INPUT_PRICE, OUTPUT_PRICE = 0.30, 2.50


def price(input_tokens: float, output_tokens: float) -> float:
    """Return what the tokens would cost without the free tier, in dollars."""
    return (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1_000_000


class LLMError(Exception):
    """The model gave no usable reply."""


@dataclass(frozen=True)
class Reply:
    data: dict[str, Any]
    input_tokens: int
    output_tokens: int
    seconds: float


class LLM(Protocol):
    def ask(self, instructions: str, message: str, schema: dict[str, Any]) -> Reply:
        """Return a JSON object that follows the schema."""


class Gemini:
    def __init__(self, client: httpx.Client | None = None, pause: float = 2) -> None:
        key = os.environ.get(KEY, "").strip()
        if not key:
            raise LLMError(f"{KEY} is not set. The README explains how to get a free key.")
        self.headers = {"Authorization": f"Bearer {key}"}
        self.client = client or httpx.Client(timeout=TIMEOUT)
        self.pause = pause

    def ask(self, instructions: str, message: str, schema: dict[str, Any]) -> Reply:
        body = {
            "model": MODEL,
            "temperature": 0,
            "reasoning_effort": EFFORT,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": message},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "reply", "schema": schema, "strict": True},
            },
        }
        response, seconds = self.post(body)
        try:
            reply = response.json()
            data = json.loads(reply["choices"][0]["message"]["content"])
            usage = reply["usage"]
            if not isinstance(data, dict):
                raise TypeError("not an object")
            # Thinking tokens are only part of the total.
            tokens = usage["prompt_tokens"], usage["total_tokens"] - usage["prompt_tokens"]
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise LLMError("the model did not return the requested JSON") from error
        return Reply(data, *tokens, seconds)

    def post(self, body: dict[str, Any]) -> tuple[httpx.Response, float]:
        """Return the reply and how long the successful request took."""
        problem, wait, begin = "", 0.0, time.perf_counter()
        for attempt in range(ATTEMPTS):
            if time.perf_counter() - begin + wait > PATIENCE:
                break
            time.sleep(wait)
            wait = self.pause * 2**attempt
            start = time.perf_counter()
            try:
                response = self.client.post(URL, json=body, headers=self.headers)
            except httpx.TransportError as error:
                problem = f"no connection to the model ({type(error).__name__})"
                continue
            if response.is_success:
                return response, time.perf_counter() - start
            problem = f"the model answered with HTTP {response.status_code}"
            if response.status_code not in BUSY:
                break
            if response.status_code == TOO_MANY:
                wait = self.pause * 10  # the free tier counts requests per minute
        raise LLMError(problem)
