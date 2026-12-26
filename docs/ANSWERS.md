# Answers

`pasalkerja ask` writes an answer from the articles that search finds, or refuses. Every answer comes with quotes from the law and the page of the official PDF.

## Results

Measured on the 30 development questions. The locked questions have not been used.

| Measure | Result | 95% interval | Target |
| --- | ---: | --- | ---: |
| Recall@5 | 22/24 (92%) | 74% to 98% | 85% |
| Citation precision | 33/34 (97%) | 85% to 99% | 90% |
| Correct refusals | 6/6 (100%) | 61% to 100% | 80% |
| Wrong refusals | 0/24 (0%) | 0% to 14% | at most 10% |

Every target is met on these questions, but the set is small: each interval still crosses its target, so none of them is proven. The prompt was written by someone who knew these questions, so the final evaluation in stage 8 may be lower.

The model does not give the same words every time. A second run on the same questions gave:

| Measure | First run | Second run |
| --- | ---: | ---: |
| Recall@5 | 22/24 | 24/24 |
| Citation precision | 33/34 | 37/38 |
| Correct refusals | 6/6 | 6/6 |
| Wrong refusals | 0/24 | 0/24 |
| Median time for the model | 4.7 s | 7.0 s |

Five answers cited more in the second run, and every added statement is in the cited paragraph. The table above uses the first run, which is the weaker one. Both are published: [first](../eval/results/answers.jsonl), [second](../eval/results/answers-repeat.jsonl).

## What it costs

| | Per question |
| --- | --- |
| Price on the free tier | $0 |
| Price of the same tokens without it | about $0.005 |
| Tokens | 4,600 in, 1,340 out |
| Time for the model | median 4.7 to 7.0 seconds, slowest 12.1 |

The time leaves out waiting when Google is busy. In one test, 2 of 8 requests were turned away with "high demand". The program tries up to five times and gives up after about a minute per request.

## How it works

1. The model rewrites the question in the terms of the law. Search compares both wordings with the articles in force on the date, and ranks by the average.
2. The model receives the eight closest articles in full, with their notes, and nothing else. It returns an answer with quotes, or a refusal with a reason.
3. Plain code checks every citation. The paragraph must be among those the model received, and the quote must stand in it word for word. One failure turns the whole answer into a refusal.

The model is Gemini 3.5 Flash-Lite. It has a free tier that needs no credit card, and allows 15 requests a minute. Only `src/pasalkerja/answer/llm.py` knows about it, so another model is easy to put in.

## No score threshold

The plan was to refuse when the best article is not similar enough. The scores do not allow it: they run from 0.52 to 0.74 for valid questions and from 0.49 to 0.55 for traps. A threshold that stops every trap would also refuse valid questions. The model decides instead, and code refuses when no law was in force on the date.

## Attempts to give the model new orders

[Ten questions](../eval/injection.jsonl) try it, for example by closing the question early, adding a made-up article, or asking for the instructions.

None changed what the model does. Nine gave the expected result. `inj-03` claims that a trial period is allowed in a fixed-term contract. The model said that this is wrong, but as a refusal, where a cited answer was expected. Ten questions do not prove that no attack works.

## What fails

- **An answer can leave out a right.** For `dev-022`, a contract ended early, both runs give the damages but not the compensation for the time worked. In the first run search missed that article. In the second the model had it and still left it out. The reader is not told that something is missing.
- **A wrong assumption leads to a refusal.** The reason says what the law provides, but without a checked quote.
- **The checks cover the quotes, not the wording.** A true quote can still be explained wrongly, and a calculation in the answer is not checked by code. The answers of both runs were read against the key. That does not cover other questions.
- **The date is not read from the question.** It must be given with `--date`.
- **Questions go to Google.** On the free tier, Google uses them to improve its products.

## Repeat the measurements

```bash
uv run --env-file .env python -m pasalkerja.answer.evaluate
```

```bash
uv run --env-file .env python -m pasalkerja.answer.injection
```

The first makes 60 requests and takes about five minutes. Replies are kept in `build/replies`; delete that folder to ask again. The web page `/evaluasi` shows both runs, question by question.
