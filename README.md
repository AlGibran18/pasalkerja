# PasalKerja

[![CI](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml)

[Bahasa Indonesia](README.id.md)

PasalKerja will answer questions about Indonesian labor law. It finds the relevant articles, answers with citations to them, and refuses when the law it holds does not support an answer.

> **Status: data ready, no answers yet.** The repository holds the text of Law 27/2026 and Regulation 35/2021, checked against the official PDFs. A [question set](eval/README.md) with an approved answer key is ready. Semantic search finds every needed article in its first five results for [15 of 18 development questions](docs/SEARCH.md). It cannot write answers or use dates yet.

> **This is an information tool, not legal advice.** Check the official text or ask a professional before you act on it.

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

Find the articles closest to a question. The first run downloads a 570 MB model and prepares the index, which takes a minute or two:

```bash
uv run pasalkerja search "Kalau mau resign, harus bilang berapa lama sebelumnya?"
```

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
| 4 | Older laws and answers by date | Planned |
| 5 | Cited answers and refusals | Planned |
| 6 | API and monitoring | Planned |
| 7 | Web dashboard and public demo | Planned |
| 8 | Final evaluation and version 1.0 | Planned |

The [full plan](docs/PLAN.md) and the [progress notes](docs/PROGRESS.md) are in Indonesian. Released changes are in the [changelog](CHANGELOG.md).

## Sources

The laws come from the official [JDIH Kemnaker](https://jdih.kemnaker.go.id/peraturan/detail/3126/undang-undang-nomor-27-tahun-2026) publication. The contract limits above are in Article 82(2) of [Law 27/2026](https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf) and Article 8 of [Regulation 35/2021](https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf).

## License

The code is under the [MIT license](LICENSE).
