# Service

The API answers questions over HTTP. Prometheus collects its numbers and Grafana shows them.

```bash
docker compose up --build --wait
```

The first build downloads the 570 MB search model and indexes the laws. After that the service starts in seconds.

| Address | What |
| --- | --- |
| http://localhost:8000/docs | API, with a form to try it |
| http://localhost:3000 | Grafana |
| http://localhost:9090 | Prometheus |

All three listen on this computer only. Without a key in `.env` everything starts, but `/ask` answers with 503.

## Asking

```bash
curl --json '{"question": "Magang paling lama berapa bulan?"}' localhost:8000/ask
```

```json
{
  "note": "Tanpa tanggal kejadian, dipakai aturan hari ini (2026-12-26).",
  "answers": [
    {
      "date": "2026-12-26",
      "refused": false,
      "text": "Jangka waktu pemagangan ditetapkan paling lama 6 (enam) bulan.",
      "citations": [
        {
          "id": "uu-27-2026/pasal-38",
          "regulation": "UU 27/2026",
          "article": "38",
          "paragraph": null,
          "page": 21,
          "quote": "jangka waktu Pemagangan paling lama 6 (enam) bulan",
          "text": "Pemagangan harus dilaksanakan dengan ketentuan paling sedikit: ...",
          "notes": []
        }
      ]
    }
  ],
  "disclaimer": "Ini alat informasi, bukan nasihat hukum."
}
```

`text` in a citation is the whole paragraph, shortened here.

| Field | Meaning |
| --- | --- |
| `question` | Up to 1,000 characters |
| `date` | Day of the event, `YYYY-MM-DD`; today in Indonesia when left out |
| `ongoing` | `true` when the event began on `date` and still goes on; the answer then holds both the old and the new rule |

| Status | Meaning |
| --- | --- |
| 200 | An answer or a refusal, see `refused` |
| 411, 413 | The request does not give its size, or is over 16 kB |
| 422 | The request is wrong; no request goes to the model |
| 429 | A limit was reached; `Retry-After` gives the seconds to wait |
| 503 | The model is busy, or there is no key |

## Limits on questions

| Limit | Why |
| --- | --- |
| 5 answers a minute for each visitor | One visitor cannot use up the quota |
| 7 answers a minute in total | One answer makes two requests, and the free tier allows 15 a minute |
| 200 answers a day in total | The daily quota is not published; others report about 500 requests |

A question with `ongoing` can count as two answers. The counts live in memory, so a restart resets them. Behind a proxy or in Docker, every visitor can seem to have the same address. That must be solved before a public launch.

## Privacy

The log has one line per answer:

```json
{"event": "answer", "outcome": "answered", "seconds": 4.1, "input_tokens": 4471, "output_tokens": 903}
```

- Questions, answers, and addresses are neither logged nor stored. A test checks the log and the metrics for them.
- An address stays in memory for one minute, to count its questions.
- The search library, ONNX Runtime, reports its use to Microsoft by default. PasalKerja turns that off.
- **The question does go to Google**, which uses it to improve its products on the free tier.

## Dashboard

![Grafana dashboard with answers by outcome, refusal rate, response time, and price](images/grafana.png)

The picture shows 20 development questions, 6 of them traps, asked at a normal pace, plus a burst to reach the limit.

| Panel | Meaning |
| --- | --- |
| Tingkat penolakan | Refused by the model or held back by the citation check, out of all finished answers |
| Waktu jawab | From request to answer, including the wait when Google is busy |
| Harga tanpa tingkat gratis | What the tokens would cost. The real cost is $0 |

Counts are exact. Times are estimated from ranges, so p95 in particular is approximate: with few answers it can be higher than the slowest one.
