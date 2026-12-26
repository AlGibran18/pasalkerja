# Progress

- Tahap sekarang: 2
- Status: disetujui
- PR terakhir: set uji (`phase-2/question-set`)
- Keputusan Al:
  - 26 Desember 2026: rencana dan hasil Tahap 0 disetujui, Tahap 1 dimulai.
  - `PLAN.md` masuk repo tanpa email, dengan koreksi dari PDF resmi.
  - Commit tidak ditandatangani, karena kunci sesi cloud bukan milik Al.
  - Hasil Tahap 1 disetujui. Set uji menjadi 116 soal dengan 30 jebakan terkunci. Arti tanggal kejadian ditetapkan di `PLAN.md`.
  - Set uji memakai soal yang ada. Al tidak menulis soal sendiri, dan keterbatasan ini dicatat di `eval/README.md`.
  - Kunci jawaban dan hasil Tahap 2 disetujui, Tahap 3 dimulai. Sidik jari 86 soal ada di `eval/locked.sha256`.
- Masalah terbuka:
  - Rilis dibuat Al, karena sesi cloud tidak boleh membuatnya. `v0.1.0` dan `v0.2.0` sudah terbit; `v0.3.0` menunggu.
  - Situs BPK menolak akses otomatis. PDF diambil dari JDIH Kemnaker.
  - Unduhan model Hugging Face masih diblokir jaringan sesi cloud. Dibutuhkan di Tahap 3.
- Langkah berikutnya: merge, terbitkan `v0.3.0`, lalu bangun dan bandingkan tiga cara pencarian.
