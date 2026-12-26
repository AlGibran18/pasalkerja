# Data

`raw/` holds the official PDFs, exactly as published by [JDIH Kemnaker](https://jdih.kemnaker.go.id). [`sources.json`](raw/sources.json) records the URL, download date, SHA-256, and page count of each file. A test compares every PDF with its record, so a changed file cannot slip in.

Both PDFs are page scans with a hidden text layer. That layer has many reading errors, for example `2O2A` where the page shows 2023. The text therefore comes from a new OCR run, and the hidden layer only serves as a second reading to compare with.

`ocr/` holds both readings of every page. [`corrections.json`](corrections.json) lists the errors that no rule can repair safely. Each entry was checked against the page image.

To repeat the OCR, install Tesseract with its Indonesian data and run:

```bash
uv run python -m pasalkerja.corpus.ocr
```

Under Article 42 of Law 28/2014, legislation has no copyright in Indonesia. The MIT license of this repository covers the code only.
