# Data quality

This page records how the text of Law 27/2026 and Regulation 35/2021 was checked, what was wrong, and what is still uncertain. Checked on 26 December 2026.

## Result

| Check | Law 27/2026 | Regulation 35/2021 |
| --- | ---: | ---: |
| Articles, complete and in order | 313 of 313 | 66 of 66 |
| Chapters | 23 | 9 |
| Records | 778 | 160 |
| Empty records | 0 | 0 |
| Random articles compared with the page image | 20 | 5 |
| Articles whose words and numbers match | 20 | 5 |

The samples come from `random.Random(20261226).sample`. They were read by Claude, not yet by a person.

- Law 27/2026: 5, 23, 40, 51, 54, 57, 82, 105, 154, 194, 208, 211, 215, 221, 227, 237, 267, 292, 308, 309
- Regulation 35/2021: 15, 21, 39, 52, 56

The sample still found two layout errors, which were then repaired everywhere:

- In Article 227, the sentence that closes the list was joined to its last item. This changes the legal meaning, so every list was checked and 17 places in Law 27/2026 and three in Regulation 35/2021 were corrected. One was Article 311, where "dicabut dan dinyatakan tidak berlaku" seemed to cover only item b.
- In Article 21 of Regulation 35/2021, a space was missing after "(delapan)".

The elucidation was sampled separately, from articles where it says more than "Cukup jelas". All 14 match the page images: Law 27/2026 Articles 9, 16, 19, 34, 70, 111, 129, 146, 157, 195 and Regulation 35/2021 Articles 10, 23, 42, 58.

A later scan for stray punctuation found two more errors in Law 27/2026, a missing bracket in Article 121(3) and a dot in Article 156(1). Both are repaired, and a test now looks for such marks.

## Reading errors

| Printed | Read as | Repaired by |
| --- | --- | --- |
| 2023, 300 | `2O2A`, `3OO` (hidden text layer) | New OCR run |
| (1), (5) | `(l)`, `(S5)` | Rule |
| 100%, 50%, 2% | `1006`, `500`, `26` | Rule, using the words that follow |
| huruf l | `huruf 1` | Rule |
| c., f., o. | `Cc.`, `fl. '`, `Oo.` | Order of the list |
| ; | `,` or `:` | Second reading and order of the list |
| (1), (6) | `(4)`, `(56)` | Correction, found by the order check |
| masa kerja/12 x 1 bulan Upah | `masa kerja x 1 bulan Upah` and a stray `12` | Correction |

[`corrections.json`](../data/corrections.json) holds 51 corrections: 31 reading errors and 20 closing sentences.

## Automatic checks

These run in CI:

- Article, paragraph, and list marks must follow their order.
- Digits must agree with the words next to them, as in "1,75 (satu koma tujuh puluh lima)".
- The internal references "dimaksud dalam Pasal …" and "pada ayat …" must point to an existing paragraph.
- The words of both readings are compared on every page.
- The stored records must match what the code produces.

## Facts checked in the official PDF

| Claim in the plan | Result |
| --- | --- |
| Law 27/2026 has 23 chapters and 313 articles | Correct |
| Promulgated on 28 October 2026 and in force on the same day (Article 313) | Correct, page 128 |
| Fixed-term contracts: two years plus two extensions of up to one year (Article 82(2)) | Correct, page 37 |
| Fixed-term contracts under Regulation 35/2021: five years with extensions (Article 8) | Correct |
| Regulation 35/2021 stays in force where it does not conflict (Article 310) | Correct |
| Law 13/2003 is repealed (Article 311) | Correct |
| Law 6/2023: Article 81 of the annex is repealed | Incomplete. Article 80 letter a is repealed too |
| Transitional rules are Articles 300 to 309 | Partly. Chapter XXII covers 300 to 306. Articles 307 to 309 are in the closing chapter but also deal with the transition |
| No transitional rule for running fixed-term contracts | Correct |

## Known limits

- Article and paragraph references have no spelled-out number. If both readings share an error there and the wrong target exists, no check notices it.
- Separate sentences in the elucidation are not always kept as separate paragraphs.
- Whether Regulation 35/2021 conflicts with Law 27/2026 is a legal question. The data marks the whole regulation as `conditional` and does not decide it per article.
