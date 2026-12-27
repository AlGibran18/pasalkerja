# PasalKerja

[![CI](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml)

[Bahasa Indonesia](README.id.md)

PasalKerja answers questions about Indonesian labor law. It finds the relevant articles, answers with citations to them, and refuses when the law it holds does not support an answer.

> **Status: answers with citations work on a web page, through an API, and on the command line.** The repository holds six regulations, from Law 13/2003 to Law 27/2026, [checked against the official PDFs](docs/DATA_QUALITY.md). Answers use only the law in force on the date of the event, and code checks every quote. In the final test, [48 of 56 answers were right and complete, and 28 of 30 traps were refused](#results).

> **This is an information tool, not legal advice.** Check the official text or ask a professional before you act on it.

**[Open the demo](https://algibran18.github.io/pasalkerja/)**: 19 questions with stored answers for five periods of the law, without an account. [Watch it in 53 seconds, with captions](docs/demo.mp4). To ask your own question, [run it yourself](#quick-start).

![The page with a question, a timeline of the laws, the answer, and the marked lines in the official PDF](docs/images/ask.png)

## The problem

On 28 October 2026, Law 27/2026 replaced the 2003 Manpower Law and the labor articles of the Job Creation Law. The limit for a fixed-term contract, for example, went from five years in total to two years plus at most two extensions of up to one year each.

An answer that was right in September 2026 can therefore be wrong today, and older articles online still describe the old rules. A language model that learned from them can repeat an outdated rule with confidence.

## What sets it apart

| Goal | How it is shown |
| --- | --- |
| **Aware of time** | The same question gets the rule that applied on the date of the event |
| **Measured** | Keyword, semantic, and combined search are compared on the same questions, with their failures published |
| **Willing to refuse** | Questions the law does not cover are part of the test, and the refusal rate is reported |

## Results

The final evaluation asked 86 questions once. They were locked before the search was built, and [its rules were fixed beforehand](eval/README.md#the-final-evaluation).

| Measure | Result | 95% interval | Target |
| --- | ---: | --- | ---: |
| Every needed article is in the first five results | 50/56 (89%) | 79% to 95% | 85% |
| Citations that are in the answer key | 74/80 (92%) | 85% to 97% | 90% |
| Traps that were refused | 28/30 (93%) | 79% to 98% | 80% |
| Valid questions that were refused | 2/56 (4%) | 1% to 12% | at most 10% |

Every target is met, but none is proven, because each interval still crosses its target. The AI assistant that wrote the questions also built the system, so real questions may be harder.

Read against the key, 48 of 56 answers were right and complete, 5 left something out, 1 was wrong, and 2 were refusals. [The failures are described one by one](docs/ANSWERS.md#what-fails).

The search alone, before the model rewords the question:

| Method | Found |
| --- | ---: |
| Keywords (BM25) | 31/56 (55%) |
| **Meaning (BGE-M3)** | **47/56 (84%)** |
| Both together | 39/56 (70%) |

One command rebuilds these figures from the saved answers, without a key:

```bash
uv run python -m pasalkerja.evaluation.summary
```

## How it works

```mermaid
flowchart LR
  Q["Question and date"] --> R["Model rewrites it<br>in legal terms"]
  R --> S["Search the articles<br>in force on that date"]
  S --> A["Model answers with quotes,<br>or refuses"]
  A --> C{"Code finds every<br>quote in the law?"}
  C -- yes --> Y["Answer, with the lines<br>marked in the official PDF"]
  C -- no --> N["Refusal"]
```

1. **Data.** Six official PDFs become 1,851 records, one per paragraph (or per article without paragraphs), each with the dates between which it applied. [How they were checked](docs/DATA_QUALITY.md).
2. **Search.** The date first removes what did not apply. BGE-M3 then compares the meaning of the question with the rest, on an ordinary processor. [How it was chosen](docs/SEARCH.md).
3. **Answer.** Gemini 3.5 Flash-Lite sees only the eight closest articles. It answers with quotes or refuses, and plain code checks each quote word for word. [How it is measured](docs/ANSWERS.md).
4. **Service.** FastAPI serves the answers and the React page. Prometheus and Grafana show the refusals, the response time, and the tokens. [How to run it](docs/SERVICE.md).

## Decisions

| Decision | Reason |
| --- | --- |
| Search by meaning, not by keywords or both | It found 21 of 24 development questions. Keywords found 13, and both together 20 |
| The date filters before the search ranks | Without it, the first result was outdated for 7 to 10 of 24 questions |
| No score threshold for refusals | The scores of valid questions and traps overlap, so a threshold would refuse valid ones |
| Code checks the quotes, not a second model | The check gives the same result every time and costs nothing |
| Files instead of a vector database | A search over 2,214 passages takes about 60 ms |
| The public demo shows stored answers | It stays free, and no visitor's question leaves the browser |

## Weaknesses

- An old rule can still win. In the final test, a contract of November 2026 was answered with Regulation 35/2021, although Law 27/2026 already applied.
- Severance amounts can be missed, because they need two articles at once. It happened twice in the final test.
- An answer can leave out a right, and the reader is not told.
- The check covers the quote, not the explanation. A true quote can still be explained wrongly.
- Ministerial and regional regulations are missing, and so are Constitutional Court rulings on Law 13/2003 from before 2020.
- The AI assistant that wrote the test questions also built the system, so real questions may be harder. No lawyer has reviewed the answers.
- The date must be filled in. It is not read from the question.

## Quick start

You need [Git](https://git-scm.com) and [uv](https://docs.astral.sh/uv/getting-started/installation/). uv downloads Python 3.12 if it is missing.

```bash
git clone https://github.com/AlGibran18/pasalkerja.git
```

```bash
cd pasalkerja
```

```bash
uv sync
```

```bash
uv run pasalkerja --version
```

Find the articles closest to a question. The first run downloads a 570 MB model and prepares the index, which takes about two minutes:

```bash
uv run pasalkerja search "Kalau mau resign, harus bilang berapa lama sebelumnya?"
```

Add the date of the event to search the law of that day. Compare this result with the one for 2026-11-20:

```bash
uv run pasalkerja search "Berapa lama maksimal kontrak kerja, termasuk perpanjangannya?" --date 2025-03-03
```

Add `--ongoing` when the contract is still running. Search then shows the old and the new rule, because the law does not say which one applies.

Answers need a free Gemini key. Create one in [Google AI Studio](https://aistudio.google.com/apikey) without linking a billing account, then put it in `.env`:

```bash
cp .env.example .env
```

```bash
uv run --env-file .env pasalkerja ask "Kontrakku dibuat Maret 2025. Paling lama berapa tahun?" --date 2025-03-03
```

On the free tier, Google uses what you send to improve its products, so do not type personal data.

Start the [API, Prometheus, and Grafana](docs/SERVICE.md) with [Docker](https://docs.docker.com/get-started/get-docker/). The first start takes a few minutes:

```bash
docker compose up --build --wait
```

Then open http://localhost:8000, try the API at http://localhost:8000/docs, and see the numbers at http://localhost:3000.

Run the same checks as CI:

```bash
uv run ruff check .
```

```bash
uv run ruff format --check .
```

```bash
uv run mypy
```

```bash
uv run pytest
```

## Roadmap

| Stage | Result | Status |
| --- | --- | --- |
| 0 | Project foundation and CI | Done |
| 1 | Law 27/2026 and Regulation 35/2021 split into articles and checked against the official PDFs | [Done](docs/DATA_QUALITY.md) |
| 2 | 116 test questions with reviewed answers | [Done](eval/README.md) |
| 3 | Search methods compared | [Done](docs/SEARCH.md) |
| 4 | Older laws and search by date | [Done](docs/SEARCH.md) |
| 5 | Cited answers and refusals | [Done](docs/ANSWERS.md) |
| 6 | API and monitoring | [Done](docs/SERVICE.md) |
| 7 | Web dashboard and public demo | [Done](https://algibran18.github.io/pasalkerja/) |
| 8 | Final evaluation and version 1.0 | [Done](docs/ANSWERS.md) |

The [full plan](docs/PLAN.md) and the [progress notes](docs/PROGRESS.md) are in Indonesian. Released changes are in the [changelog](CHANGELOG.md).

## Sources

The laws come from the official [JDIH Kemnaker](https://jdih.kemnaker.go.id/peraturan/detail/3126/undang-undang-nomor-27-tahun-2026) publication. The contract limits above are in Article 82(2) of [Law 27/2026](https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf) and Article 8 of [Regulation 35/2021](https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf).

## License

The code is under the [MIT license](LICENSE). The page uses Mona Sans (SIL Open Font License) and TeX Gyre Bonum ([GUST Font License](web/src/fonts/GUST-FONT-LICENSE.txt)).
