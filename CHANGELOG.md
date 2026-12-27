# Changelog

## Unreleased

- Add captions to the recording of the demo, in English and Indonesian.
- Open the README with a banner, an animated tour, and a summary, and refresh the screenshots.

## 1.0.0

The final evaluation. All four targets are met on 86 locked questions, but the ranges are wide and still cross them.

- Run the final evaluation once on the 86 locked questions, and publish every answer.
- Show the final evaluation on the web page, with a note for each answer that is wrong or incomplete.
- Explain the results, the architecture, the decisions, and the weaknesses in the README.
- Rebuild and print the published figures with one command, which CI checks.
- Add a short recording of the demo.

## 0.8.0

A web page and a public demo.

- Publish a demo on GitHub Pages that needs no server and no account. It answers 19 questions for any date in five periods of the law.
- Add a web page with the answer beside the official PDF, where the quoted lines are marked.
- Compare the answers to one question on two dates.
- Show the evaluation on the web, with every question, both answers, and what went wrong, taken from the result files.
- Explain how it works, which laws it holds, and what it cannot do.
- Save the response time with every evaluated answer.
- Send the marked lines, the whole article, and the provisions that were checked before a refusal with each answer.
- Refuse broken characters and requests over 16 kB, and stop sending a wrong request back.
- Keep a law without an end date in force on the last possible day.

## 0.7.0

A service. PasalKerja now answers over HTTP, with monitoring.

- Add `POST /ask`, with limits for each visitor, each minute, and each day.
- Start the API, Prometheus, and Grafana with `docker compose up --build --wait`.
- Log every answer without the question, the answer, or the address.
- Turn off the usage reports that ONNX Runtime sends to Microsoft by default.
- Use the date in Indonesia for "today". A server on UTC was a day behind until 7 in the morning.
- Stop waiting for a busy model after about a minute per request, and survive a reply that is not JSON.

## 0.6.0

Answers. PasalKerja now answers questions, or refuses and says why.

- Add `pasalkerja ask`, which answers with quotes from the law and the page of the official PDF.
- Hold back an answer when a quote is not in the cited paragraph.
- Search with the question and with a version in legal terms.
- Publish the answers to the 30 development questions and the results of ten attempts to mislead the model.
- Refuse an empty question instead of returning unrelated articles.
- Warn when `--date` lies in the future, and explain a wrong date.
- Keep the saved index intact when a search is stopped while writing it.

## 0.5.0

Search by date. PasalKerja still cannot answer questions.

- Add Law 13/2003 and its amendments in Law 11/2020, Perppu 2/2022, and Law 6/2023, with the period of every article.
- Add the 21 provisions whose meaning changed with Constitutional Court ruling 168/PUU-XXI/2023.
- Search only the law in force on `--date`, or on today when it is left out.
- Show the old and the new rule with `--ongoing`, for a contract that is still running.
- Warn when a result comes from Regulation 35/2021 after 27 October 2026.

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
