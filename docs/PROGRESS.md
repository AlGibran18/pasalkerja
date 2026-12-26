# Progress

- Tahap sekarang: 3
- Status: menunggu ACC hasil
- PR terakhir: pencarian (`phase-3/search`)
- Keputusan Al:
  - 26 Desember 2026: rencana dan hasil Tahap 0 disetujui, Tahap 1 dimulai.
  - `PLAN.md` masuk repo tanpa email, dengan koreksi dari PDF resmi.
  - Commit tidak ditandatangani, karena kunci sesi cloud bukan milik Al.
  - Hasil Tahap 1 disetujui. Set uji menjadi 116 soal dengan 30 jebakan terkunci. Arti tanggal kejadian ditetapkan di `PLAN.md`.
  - Set uji memakai soal yang ada. Al tidak menulis soal sendiri, dan keterbatasan ini dicatat di `eval/README.md`.
  - Kunci jawaban dan hasil Tahap 2 disetujui, Tahap 3 dimulai. Sidik jari 86 soal ada di `eval/locked.sha256`.
  - Sesi cloud memakai environment `pasalkerja` yang boleh mengunduh model dari Hugging Face.
- Masalah terbuka:
  - Rilis dibuat Al, karena sesi cloud tidak boleh membuatnya. `v0.1.0` dan `v0.2.0` sudah terbit; `v0.3.0` menunggu.
  - Situs BPK menolak akses otomatis. PDF diambil dari JDIH Kemnaker.
  - Recall@5 terbaik 83% (15 dari 18), sedikit di bawah target 85%. Rinciannya di `SEARCH.md`.
  - Menunggu keputusan Al: vektor disimpan di berkas dulu, PostgreSQL dan pgvector tidak dipakai kecuali terbukti perlu.
  - Unduhan model lewat jalur `xet` diblokir jaringan sesi cloud. Pakai `HF_HUB_DISABLE_XET=1`.
- Langkah berikutnya: tunggu ACC, merge, rilis `v0.4.0`, lalu Tahap 4: peraturan lama dan tanggal kejadian.
