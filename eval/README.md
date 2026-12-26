# Evaluation

116 questions in everyday Indonesian, with the answer and the articles that support it.

| Kind | Development | Locked |
| --- | ---: | ---: |
| Direct | 15 | 35 |
| Time-aware | 6 | 14 |
| Several articles | 3 | 7 |
| Trap | 6 | 30 |

- `dev.jsonl` is for tuning. `locked.jsonl` is scored once, in stage 8. It is public like the rest of the repository, so "locked" means not used for tuning, not secret.
- `older_laws.jsonl` holds the articles of Law 13/2003 and Law 6/2023 that the key needs, copied from the official PDFs. Those laws join the index in stage 4.
- `locked.sha256` holds the fingerprint of the locked questions, approved on 26 December 2026. A test fails if they change.

## Fields

| Field | Meaning |
| --- | --- |
| `kind` | `direct`, `time`, `combined`, or `trap` |
| `date` | Date of the event, for time-aware questions |
| `answer` | Short answer |
| `sources` | Groups of records. Every group is needed; any record in a group satisfies it |
| `trap_reason` | Why a trap must be refused |

The date of the event is the day a contract was made or extended, or the day of dismissal. For working conditions such as overtime, it is the day the work was done. Without a date, the law of today applies.

## Scoring

A system writes one JSON line per question:

```json
{"id": "dev-001", "retrieved": ["uu-27-2026/pasal-86/ayat-1"], "cited": ["uu-27-2026/pasal-86/ayat-1"], "refused": false}
```

```bash
uv run python -m pasalkerja.evaluation.score results.jsonl
```

| Measure | Meaning |
| --- | --- |
| Recall@5 | The first five records cover every article the answer needs |
| Citation precision | Share of cited articles that are in the key |
| Correct refusals | Share of traps refused |
| Wrong refusals | Share of valid questions refused |

Articles are compared without their paragraph. Each rate comes with a Wilson 95% interval. Citations of one answer are not independent, so the interval of citation precision is too narrow.

The scorer does not judge the wording of an answer. A cited article that is relevant but missing from the key counts as wrong.

## Reviewing the key

This writes `build/review.html`, a page with each question beside the text of the law:

```bash
uv run python -m pasalkerja.evaluation.review
```

## Limits

- Claude wrote all the questions and also builds the system, so the questions may suit the system better than real ones would. The project owner approved the key.
- The key covers what the law says, not how courts apply it.
