# Changelog

## 0.4.0

Search. PasalKerja finds articles but still cannot answer questions.

- Add keyword, semantic, and fused search, with a comparison on 18 development questions.
- Add `pasalkerja search`, which shows the five closest articles.
- Stop a change in CI when it lowers Recall@5.

## 0.3.0

The question set. PasalKerja still cannot answer questions.

- Add 116 questions with an answer key, 86 of them locked until the final evaluation, with their SHA-256 on record.
- Add a scorer with 95% confidence intervals and a page for reviewing the key.
- Repair two stray punctuation marks in Law 27/2026.

## 0.2.0

The text of Law 27/2026 and Regulation 35/2021, one record per paragraph. PasalKerja still cannot answer questions.

- Add the official PDFs of Law 27/2026 and Regulation 35/2021 with their URL, download date, and SHA-256.
- Read every page with OCR and repair reading errors with tested rules and a list of corrections checked against the page images.
- Split both regulations into 938 records, one per paragraph, with their elucidation, dates, status, and PDF page.
- Compare 25 random articles with the page images, repair closing sentences of lists, and publish the [data quality report](docs/DATA_QUALITY.md).

## 0.1.0

The project foundation. PasalKerja cannot answer questions yet.

- Add an installable Python 3.12 package with the `pasalkerja` command and locked dependencies.
- Check lint, format, types, and tests in CI, starting from the installation commands in the README.
- Describe the problem, goals, and status in English and Indonesian.
- Add the project plan, corrected against the official text of Law 27/2026.
