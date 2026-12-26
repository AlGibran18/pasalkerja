# Data

`raw/` holds the official PDFs, exactly as published by [JDIH Kemnaker](https://jdih.kemnaker.go.id). [`sources.json`](raw/sources.json) records the URL, download date, SHA-256, and page count of each file. A test compares every PDF with its record, so a changed file cannot slip in. Perppu 2/2022 is not stored here because it is 64 MB. The OCR script downloads it and checks its SHA-256.

Law 13/2003 and Law 11/2020 are typed, so their text is used directly. The other four PDFs are page scans with a hidden text layer. That layer has many reading errors, for example `2O2A` where the page shows 2023. The text therefore comes from a new OCR run, and the hidden layer only serves as a second reading to compare with.

`ocr/` holds both readings of every page. [`corrections.json`](corrections.json) lists the errors that no rule can repair safely. Each entry was checked against the page image. A `¶` in front of a line marks a sentence that closes a whole list.

To repeat the OCR, install Tesseract with its Indonesian data and run:

```bash
uv run python -m pasalkerja.corpus.ocr
```

Under Article 42 of Law 28/2014, legislation has no copyright in Indonesia. The MIT license of this repository covers the code only.

`processed/` holds one JSON line per paragraph (*ayat*), or per article when it has no paragraphs:

| Field | Meaning |
| --- | --- |
| `id` | For example `uu-27-2026/pasal-82/ayat-2` |
| `regulation`, `chapter`, `chapter_title`, `article`, `paragraph` | Place in the law; `paragraph` is null for an article without paragraphs |
| `text` | The text of the law, with each list item on its own line |
| `elucidation` | The official *Penjelasan*. If it covers a whole article, each of its paragraphs carries it |
| `effective_from`, `effective_to` | First and last day; `effective_to` is null while the rule applies |
| `status`, `status_note` | `in_force`, `conditional`, or `replaced`, with the reason |
| `source_page`, `elucidation_page` | Page in the PDF, counted from 1 |
| `source_sha256` | Fingerprint of the PDF |

An article of Law 13/2003 that a later law amended has one version per law, such as `uu-13-2003/pasal-59/ayat-4` and `uu-6-2023/pasal-59/ayat-1`.

[`rulings.json`](rulings.json) holds the meanings that Constitutional Court ruling 168/PUU-XXI/2023 gave to 21 provisions of Law 6/2023.

Rebuild the records from the stored readings:

```bash
uv run python -m pasalkerja.corpus.build
```
