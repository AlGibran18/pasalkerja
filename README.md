# PasalKerja

[![CI](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml)

[Bahasa Indonesia](README.id.md)

PasalKerja answers questions about Indonesian labor law. It finds the relevant articles, answers with citations to them, and refuses when the law it holds does not support an answer.

> **Status: answers with citations work on a web page, through an API, and on the command line.** The repository holds six regulations, from Law 13/2003 to Law 27/2026, [checked against the official PDFs](docs/DATA_QUALITY.md). Answers use only the law in force on the date of the event, and code checks every quote. On 30 development questions, [33 of 34 citations were right, all 6 traps were refused, and no valid question was](docs/ANSWERS.md). The final test on 86 other questions is still to come.

> **This is an information tool, not legal advice.** Check the official text or ask a professional before you act on it.

**[Open the demo](https://algibran18.github.io/pasalkerja/)**: 19 questions with stored answers for five periods of the law, without an account. To ask your own question, [run it yourself](#quick-start).

![The page with a question, a timeline of the laws, the answer, and the marked lines in the official PDF](docs/images/ask.png)

## The problem

On 28 October 2026, Law 27/2026 replaced the 2003 Manpower Law and the labor articles of the Job Creation Law. The limit for a fixed-term contract, for example, went from five years in total to two years plus at most two extensions of up to one year each.

An answer that was right in September 2026 can therefore be wrong today, and older articles online still describe the old rules. A language model that learned from them can repeat an outdated rule with confidence.

## What sets it apart

| Goal | How it will be shown |
| --- | --- |
| **Aware of time** | The same question gets the rule that applied on the date of the event |
| **Measured** | Keyword, semantic, and combined search are compared on the same questions, with their failures published |
| **Willing to refuse** | Questions the law does not cover are part of the test, and the refusal rate is reported |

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
| 8 | Final evaluation and version 1.0 | Planned |

The [full plan](docs/PLAN.md) and the [progress notes](docs/PROGRESS.md) are in Indonesian. Released changes are in the [changelog](CHANGELOG.md).

## Sources

The laws come from the official [JDIH Kemnaker](https://jdih.kemnaker.go.id/peraturan/detail/3126/undang-undang-nomor-27-tahun-2026) publication. The contract limits above are in Article 82(2) of [Law 27/2026](https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf) and Article 8 of [Regulation 35/2021](https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf).

## License

The code is under the [MIT license](LICENSE). The page uses Mona Sans (SIL Open Font License) and TeX Gyre Bonum ([GUST Font License](web/src/fonts/GUST-FONT-LICENSE.txt)).
