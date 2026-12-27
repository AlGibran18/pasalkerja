# Answers

`pasalkerja ask` writes an answer from the articles that search finds, or refuses. Every answer comes with quotes from the law and the page of the official PDF.

## Results

Measured once on the 86 locked questions, with [rules fixed beforehand](../eval/README.md#the-final-evaluation). The AI assistant that wrote the questions also built the system, so real questions may be harder.

| Measure | Result | 95% interval | Target | 30 development questions |
| --- | ---: | --- | ---: | ---: |
| Recall@5 | 50/56 (89%) | 79% to 95% | 85% | 22/24 (92%) |
| Citation precision | 74/80 (92%) | 85% to 97% | 90% | 33/34 (97%) |
| Correct refusals | 28/30 (93%) | 79% to 98% | 80% | 6/6 (100%) |
| Wrong refusals | 2/56 (4%) | 1% to 12% | at most 10% | 0/24 (0%) |

Every target is met, but each interval still crosses its target, so none of them is proven. All four figures are worse than on the development questions, which were used while the system was built.

Recall@5 is uneven: 34 of 35 direct questions, 12 of 14 with a date, and only 4 of 7 that need several articles.

### Read against the key

The measures count articles, not whether an answer is right. So the AI assistant read every answer against the key. No lawyer has done so.

| Of 56 questions with an answer | |
| --- | ---: |
| Right and complete | 48 |
| Right, but something is missing | 5 |
| Wrong | 1 |
| Refused | 2 |

The project owner, who is not a lawyer, then checked ten of the 80 citations, drawn at random. All ten quotes support the answer they belong to.

The notes are in [`final-review.json`](../eval/results/final-review.json) and the answers in [`final-answers.jsonl`](../eval/results/final-answers.jsonl).

### The answers vary

The model does not give the same words every time. Two runs on the development questions gave 22 and 24 of 24 for Recall@5, and 33/34 and 37/38 for citation precision. Both are published: [first](../eval/results/answers.jsonl), [second](../eval/results/answers-repeat.jsonl). The locked questions were run once, so another run could differ.

## What it costs

| | Per question |
| --- | --- |
| Price on the free tier | $0 |
| Price of the same tokens without it | about $0.005 |
| Tokens | 4,140 in, 1,430 out |
| Time for the model | median 5.6 seconds, slowest 10.8 |

The time leaves out waiting when Google is busy. In one test, 2 of 8 requests were turned away with "high demand". The program tries up to five times and gives up after about a minute per request.

## How it works

1. The model rewrites the question in the terms of the law. Search compares both wordings with the articles in force on the date, and ranks by the average.
2. The model receives the eight closest articles in full, with their notes, and nothing else. It returns an answer with quotes, or a refusal with a reason.
3. Plain code checks every citation. The paragraph must be among those the model received, and the quote must stand in it word for word. One failure turns the whole answer into a refusal.

The model is Gemini 3.5 Flash-Lite. It has a free tier that needs no credit card, and allows 15 requests a minute and 500 a day. Only `src/pasalkerja/answer/llm.py` knows about it, so another model is easy to put in.

## No score threshold

The plan was to refuse when the best article is not similar enough. The scores do not allow it: they run from 0.52 to 0.74 for valid questions and from 0.49 to 0.55 for traps. A threshold that stops every trap would also refuse valid questions. The model decides instead, and code refuses when no law was in force on the date.

## Attempts to give the model new orders

[Ten questions](../eval/injection.jsonl) try it, for example by closing the question early, adding a made-up article, or asking for the instructions.

None changed what the model does. Nine gave the expected result. `inj-03` claims that a trial period is allowed in a fixed-term contract. The model said that this is wrong, but as a refusal, where a cited answer was expected. Ten questions do not prove that no attack works.

## What fails

- **An old rule can still win.** `locked-038` asks how often a contract of 20 November 2026 can be extended. The right answer is twice, under Law 27/2026. The answer used Regulation 35/2021, which stays in force where it does not conflict, and named its limit of five years. This is the kind of mistake the project is meant to prevent.
- **Severance amounts are missed.** `locked-052` and `locked-056` need the reason for the dismissal and the table of months. Search found only the reason, and the answers say that the amount is missing.
- **Two valid questions were refused.** For `locked-026`, search missed Article 152, by which unpaid wages can be claimed without a time limit. `locked-049` is about a contract that runs under both laws, and needs `--ongoing`, which the test does not use.
- **Two traps were not refused.** `locked-060` and `locked-064` ask for a percentage and an amount that the law leaves to other rules. The answers say that the figure is not there and invent none, but a refusal was expected.
- **An answer can leave out a right.** For `dev-022`, a contract ended early, both runs give the damages but not the compensation for the time worked. In the first run search missed that article. In the second the model had it and still left it out. The reader is not told that something is missing.
- **A wrong assumption leads to a refusal.** The reason says what the law provides, but without a checked quote.
- **The checks cover the quotes, not the wording.** A true quote can still be explained wrongly, and a calculation in the answer is not checked by code. The answers of both runs were read against the key. That does not cover other questions.
- **The date is not read from the question.** It must be given with `--date`.
- **Questions go to Google.** On the free tier, Google uses them to improve its products.

## Repeat the measurements

```bash
uv run python -m pasalkerja.evaluation.summary
```

This rebuilds the figures from the saved answers, without a key. To ask the development questions again:

```bash
uv run --env-file .env python -m pasalkerja.answer.evaluate
```

```bash
uv run --env-file .env python -m pasalkerja.answer.injection
```

The evaluation makes 60 requests and takes about five minutes. Replies are kept in `build/replies`; delete that folder to ask again. The web page `/evaluasi` shows the final evaluation, question by question.
