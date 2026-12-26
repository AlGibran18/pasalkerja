# Progress

- Tahap sekarang: 2
- Status: menunggu ACC hasil
- PR terakhir: set uji (`phase-2/question-set`)
- Keputusan Al:
  - 26 Desember 2026: rencana dan hasil Tahap 0 disetujui, Tahap 1 dimulai.
  - `PLAN.md` masuk repo tanpa email, dengan koreksi dari PDF resmi.
  - Commit tidak ditandatangani, karena kunci sesi cloud bukan milik Al.
  - Hasil Tahap 1 disetujui. Set uji menjadi 116 soal dengan 30 jebakan terkunci. Arti tanggal kejadian ditetapkan di `PLAN.md`.
  - Set uji memakai soal yang ada. Al tidak menulis soal sendiri, dan keterbatasan ini dicatat di `eval/README.md`.
- Masalah terbuka:
  - Rilis dibuat Al, karena sesi cloud tidak boleh membuatnya. `v0.1.0` sudah terbit; `v0.2.0` menunggu.
  - Kunci jawaban menunggu persetujuan Al.
  - Situs BPK menolak akses otomatis. PDF diambil dari JDIH Kemnaker.
  - Unduhan model Hugging Face masih diblokir jaringan sesi cloud. Dibutuhkan di Tahap 3.
- Langkah berikutnya: setelah kunci disetujui, catat SHA-256 soal terkunci di `eval/locked.sha256`, merge, lalu mulai Tahap 3.
