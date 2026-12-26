"""The answers stored for the web page must be real, current, and in the shape of the API."""

import json

from pydantic import TypeAdapter

from pasalkerja.answer.answer import plain
from pasalkerja.examples import EXAMPLES, QUESTIONS, Example
from pasalkerja.search.engine import SearchEngine, in_force


def test_stored_answers_rest_on_the_law_of_their_date() -> None:
    text = EXAMPLES.read_text(encoding="utf-8")
    examples = TypeAdapter(list[Example]).validate_json(text)
    assert [example.model_dump(mode="json") for example in examples] == json.loads(text)
    assert [
        (example.label, example.question, [str(answer.date) for answer in example.answers])
        for example in examples
    ] == QUESTIONS
    records = {record.id: record for record in SearchEngine().records}
    for example in examples:
        for answer in example.answers:
            assert answer.refused == (not answer.citations)
            assert answer.refused == bool(answer.checked)
            for citation in answer.citations:
                record = records[citation.id]
                assert in_force(record, str(answer.date))
                assert citation.text == record.text
                assert plain(citation.quote) in plain(record.text)
                assert all(scan.boxes for scan in citation.scans)
