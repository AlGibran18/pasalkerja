# Search

Search takes a question and the date of the event, and looks only at the law in force on that date. Without a date it uses today and says so.

## Final result

Measured once on the 56 locked questions that have an answer, without help from the language model.

| Method | Recall@5 | 95% interval | Direct | Time-aware | Several articles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Keyword (BM25) | 55% (31/56) | 42% to 68% | 23/35 | 8/14 | 0/7 |
| **Semantic (BGE-M3)** | **84% (47/56)** | 72% to 91% | 32/35 | 11/14 | 4/7 |
| Keyword and semantic, fused | 70% (39/56) | 57% to 80% | 28/35 | 10/14 | 1/7 |

The order is the same as on the development questions, so the choice of semantic search holds. Its 84% is just below the target of 85%. With the model's rewording of the question, as in the real system, [it reaches 89%](ANSWERS.md). Without the date, the first result was not in force for 21 of 56 questions.

## How the method was chosen

Three methods were compared on the 24 development questions that have an answer. A question counts as found when every article its answer needs is in the first five results.

| Method | Recall@5 | 95% interval | Direct | Time-aware | Several articles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Keyword (BM25) | 54% (13/24) | 35% to 72% | 9/15 | 4/6 | 0/3 |
| **Semantic (BGE-M3)** | **88% (21/24)** | 69% to 96% | 13/15 | 6/6 | 2/3 |
| Keyword and semantic, fused | 83% (20/24) | 64% to 93% | 13/15 | 6/6 | 1/3 |

Semantic search is the default: it finds the most, and it is simpler than the fused method. The gap to the fused method is one question, which proves little.

The rise from 83% in version 0.4.0 comes from adding the six time-aware questions. On the 18 older questions the result is still 15. The target is 85%, and the interval is too wide to say that it is met. These questions were also used to choose the model.

## One question, two dates

"Berapa lama maksimal kontrak kerja, termasuk perpanjangannya?"

| Date of the contract | First result | Rule |
| --- | --- | --- |
| 3 March 2025 | Regulation 35/2021, Article 8(2) | Five years in total, extensions included |
| 20 November 2026 | Law 27/2026, Article 82(2) | Two years, plus at most two extensions of up to one year each |

## What the date changes

| | Without the date | With the date |
| --- | ---: | ---: |
| Questions with every needed article in the first five | 21/24 | 21/24 |
| Questions whose first result was not in force on the date | 7 to 10 of 24 | 0/24 |

The date does not find more articles. It removes outdated ones, which would otherwise come first in seven to ten questions.

That count depends on the processor. The 8-bit model rounds differently on different machines, and versions of an article that are nearly the same can then swap places. Two CI machines gave 10 and 7. The Recall@5 figures were the same on both.

Some results carry a note:

- Regulation 35/2021 from 28 October 2026: it applies only where it does not conflict with Law 27/2026.
- Law 6/2023 from 31 October 2024: Constitutional Court ruling 168/PUU-XXI/2023 changed the meaning of 21 provisions. The note quotes the new meaning, and search also reads it.
- Law 13/2003: earlier rulings on this law are not included.

With `--ongoing`, for example for a contract that is still running, search shows the rules of the start date and of today, and says that it is not certain which applies. Law 27/2026 has no transitional rule for running contracts.

## What works

- "Kalau mau resign, harus bilang berapa lama sebelumnya?" Semantic search puts Article 231 first. The law says "pengunduran diri", so no keyword matches.
- "Magang paling lama berapa bulan?" Semantic search puts Article 38 first. Keyword search puts it fourth.

## What fails

| Question | Needed | Why semantic search misses it |
| --- | --- | --- |
| `dev-002`: a "contract worker" who never got a written contract | Article 85 | The first results are about probation and appointment letters, which use similar words |
| `dev-013`: outsourced workers on the main production line | Article 95 or 98 | The law says "alih daya" and "jasa penunjang". The word "anak" (here "staff") pulls in articles about child labor |
| `dev-022`: a contract ended four months early | Article 90 and compensation | The results are about dismissal in general, not about ending a fixed-term contract |

Fusing also loses `dev-024`, because the poor keyword ranking pushes the penalty article down.

## How it works

1. Each paragraph becomes one or more passages of about 1,000 characters, under its chapter title. A list repeats its opening line. The elucidation is added unless it says only "Cukup jelas".
2. The passages and the question become vectors. There are 2,214 passages, of which 1,934 differ, because Law 6/2023 repeats Perppu 2/2022.
3. Passages that did not apply on the date are left out. The closest of the rest win.
4. The result lists five different articles, each with its best paragraph.

The model is [BGE-M3](https://huggingface.co/BAAI/bge-m3) in an [8-bit ONNX version](https://huggingface.co/Xenova/bge-m3), pinned to one revision. Both are under the MIT license. The download is 570 MB.

## Other options tried

Measured in stage 3, on 18 questions and two regulations.

| Option | Recall@5 | Decision |
| --- | ---: | --- |
| multilingual-e5-small, 470 MB | 8/18 | Worse |
| BGE-M3 at full precision, 2.3 GB | 15/18 | Same result, about five times slower to index |
| BGE-M3 with a glossary of everyday words | 17/18 | Not used, see below |

The glossary added legal terms to a question, such as "Upah" for "gaji". It was written while looking at these questions, so 17 flatters it. When a question could only use entries that also occur in another question, the result was 16. One extra question is not enough reason to keep a glossary.

## Speed

On 4 CPU cores, a search takes about 60 ms after loading. Turning all passages into vectors takes about a minute, once. They stay in `build/vectors`.

## Limits

- The date must be given with `--date`. Search does not read it from the question.
- A rule from Regulation 35/2021 can rank above the new law. For `dev-019`, on dismissal at retirement age, it comes first although Law 27/2026 has its own article. The note warns about this, but does not decide which one applies.
- The older the date, the less is covered: ministerial decrees and regulations before 2021 are not included.
- Search always returns five articles, also for questions the law does not cover. The step that [writes the answer](ANSWERS.md) decides whether to refuse.

## Repeat the comparison

```bash
uv run python -m pasalkerja.search.compare
```

CI runs this with `--check` and fails when Recall@5 of any method falls below [the saved results](../eval/results/search.json).
