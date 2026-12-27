<p align="center">
  <img src="docs/images/banner.png" alt="PasalKerja. How long can a job contract last? On 3 March 2025, five years in total. On 20 December 2026, two years plus at most two one-year extensions.">
</p>

<p align="center">
  <a href="https://algibran18.github.io/pasalkerja/"><img src="https://img.shields.io/badge/live_demo-open-111111" alt="live demo: open"></a>
  <a href="https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml"><img src="https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml/badge.svg?branch=main" alt="Test status"></a>
  <a href="https://github.com/AlGibran18/pasalkerja/releases/latest"><img src="https://img.shields.io/github/v/release/AlGibran18/pasalkerja?color=111111" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/python-3.12-111111" alt="Python 3.12">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT license"></a>
</p>

**PasalKerja** answers questions about Indonesian labor law. It uses only the rules in force on the date of the event, quotes the article, marks the lines in the official PDF, and refuses when the law it holds has no answer.

**[Open the live demo](https://algibran18.github.io/pasalkerja/)** to try 19 questions with stored answers for five periods of the law, without an account. To ask your own question, [run it yourself](#quick-start).

[Results](#results) · [How it works](#how-it-works) · [Decisions](#decisions) · [Weaknesses](#weaknesses) · [Quick start](#quick-start) · [Documentation](#documentation) · [Bahasa Indonesia](README.id.md)

![Tour of the demo: the date changes from March 2025 to December 2026 and the answer changes with it, then a question without a legal basis is refused](docs/images/demo.gif)

The [full recording](docs/demo.mp4) takes 53 seconds and has captions.

> **This is an information tool, not legal advice.** Check the official text or ask a professional before you act on it.

## At a glance

| | |
| --- | --- |
| **Result** | 48 of 56 answers right and complete, and 28 of 30 traps refused, in one final test on locked questions |
| **Data** | Six regulations, from Law 13/2003 to Law 27/2026, as 1,851 dated records [checked against the official PDFs](docs/DATA_QUALITY.md) |
| **Search** | BGE-M3 by meaning, on an ordinary processor, after the date removes what did not apply |
| **Answers** | Gemini 3.5 Flash-Lite, with every quote checked word for word by plain code |
| **Service** | FastAPI, a React page, Docker Compose, Prometheus, and Grafana |
| **Main weakness** | The AI assistant that wrote the questions also built the system, and no lawyer has reviewed the answers |

## The problem

On 28 October 2026, Law 27/2026 replaced the 2003 Manpower Law and the labor articles of the Job Creation Law. The limit for a fixed-term contract, for example, went from five years in total to two years plus at most two extensions of up to one year each.

An answer that was right in September 2026 can therefore be wrong today, and older articles online still describe the old rules. A language model that learned from them can repeat an outdated rule with confidence.

![The same question on 3 March 2025 and on 26 December 2026, with a different answer and a different marked article](docs/images/compare.png)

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

![The four measures of the final test, each with its range and its target](docs/images/evaluation.png)

The upper line of each pair is the final test, the lower one the 30 development questions, and the upright mark is the target. The page is in Indonesian.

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

## Engineering quality

- **Tests.** CI runs more than 450 Python tests and 30 browser tests on every change, after an installation from scratch.
- **Repeatable results.** CI rebuilds the published figures from the saved answers and fails if one of them changes. It also repeats the comparison of the search methods.
- **Working instructions.** A test checks that CI runs every command of the quick start, except the ones that need a key.
- **The whole system.** CI starts every service with Docker Compose and checks the monitoring.
- **Fixed rules.** The questions, the targets, and the rules of the final test were in the repository before the test ran.

<details>
<summary><b>Monitoring</b>: refusals, response time, and tokens in Grafana</summary>

![Grafana dashboard with answers by outcome, refusal rate, response time, and price](docs/images/grafana.png)

</details>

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

<details>
<summary><b>Run the same checks as CI</b></summary>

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

</details>

## Documentation

| Topic | Guide |
| --- | --- |
| Data | [Sources](data/README.md) · [How the text was checked](docs/DATA_QUALITY.md) |
| Search | [Methods compared, and search by date](docs/SEARCH.md) |
| Answers | [Quotes, refusals, and every failure of the final test](docs/ANSWERS.md) |
| Test questions | [How they were written and locked](eval/README.md) |
| Service | [API, Docker, and monitoring](docs/SERVICE.md) |
| Project | [Changelog](CHANGELOG.md) · [Plan](docs/PLAN.md) and [progress notes](docs/PROGRESS.md), both in Indonesian |

## Sources

The laws come from the official [JDIH Kemnaker](https://jdih.kemnaker.go.id/peraturan/detail/3126/undang-undang-nomor-27-tahun-2026) publication. The contract limits above are in Article 82(2) of [Law 27/2026](https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf) and Article 8 of [Regulation 35/2021](https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf).

## License

The code is under the [MIT license](LICENSE). The page uses Mona Sans (SIL Open Font License) and TeX Gyre Bonum ([GUST Font License](web/src/fonts/GUST-FONT-LICENSE.txt)).

Built by [Al Gibran](https://github.com/AlGibran18).
