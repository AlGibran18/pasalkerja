# Data

`raw/` holds the official PDFs, exactly as published by [JDIH Kemnaker](https://jdih.kemnaker.go.id). [`sources.json`](raw/sources.json) records the URL, download date, SHA-256, and page count of each file. A test compares every PDF with its record, so a changed file cannot slip in.

Both PDFs are page scans with a hidden text layer. That layer has many reading errors, for example `2O2A` where the page shows 2023.

Under Article 42 of Law 28/2014, legislation has no copyright in Indonesia. The MIT license of this repository covers the code only.
