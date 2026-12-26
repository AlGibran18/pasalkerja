# Search

Three methods were compared on the 18 direct and combined development questions. A question counts as found when every article its answer needs is in the first five results.

| Method | Recall@5 | 95% interval | Direct | Combined questions |
| --- | ---: | ---: | ---: | ---: |
| Keyword (BM25) | 50% (9/18) | 29% to 71% | 9/15 | 0/3 |
| **Semantic (BGE-M3)** | **83% (15/18)** | 61% to 94% | 13/15 | 2/3 |
| Keyword and semantic, fused | 78% (14/18) | 55% to 91% | 13/15 | 1/3 |

Semantic search is the default: it finds the most, and it is simpler than the fused method. It is still below the target of 85%. With 18 questions, the gap to the fused method is one question, which proves little. The gap to keyword search is six.

These questions were also used to choose the model, so the final figure on the locked questions may be lower.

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
2. The 1,083 passages and the question become vectors. The closest passages win.
3. The result lists five different articles, each with its best paragraph.

The model is [BGE-M3](https://huggingface.co/BAAI/bge-m3) in an [8-bit ONNX version](https://huggingface.co/Xenova/bge-m3), pinned to one revision. Both are under the MIT license. The download is 570 MB.

## Other options tried

| Option | Recall@5 | Decision |
| --- | ---: | --- |
| multilingual-e5-small, 470 MB | 8/18 | Worse |
| BGE-M3 at full precision, 2.3 GB | 15/18 | Same result, about five times slower to index |
| BGE-M3 with a glossary of everyday words | 17/18 | Not used, see below |

The glossary added legal terms to a question, such as "Upah" for "gaji". It was written while looking at these questions, so 17 flatters it. When a question could only use entries that also occur in another question, the result was 16. One extra question is not enough reason to keep a glossary.

## Speed

On 4 CPU cores, a search takes about 60 ms after loading. Turning all passages into vectors takes about 30 seconds, once. They stay in `build/vectors`.

## Limits

- Search does not know the date yet, so a result can come from either regulation. Time-aware questions wait for stage 4.
- Search always returns five articles, also for questions the law does not cover. Refusals come in stage 5.

## Repeat the comparison

```bash
uv run python -m pasalkerja.search.compare
```

CI runs this with `--check` and fails when Recall@5 of any method falls below [the saved results](../eval/results/search.json).
