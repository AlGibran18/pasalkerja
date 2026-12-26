# PasalKerja

[![CI](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml)

[English](README.md)

PasalKerja menjawab pertanyaan tentang hukum ketenagakerjaan Indonesia. Sistem mencari pasal yang relevan, menjawab dengan kutipan pasal itu, dan menolak bila peraturan yang dimilikinya tidak mendukung jawaban.

> **Status: sudah bisa menjawab dengan kutipan lewat halaman web, API, dan baris perintah.** Repo ini berisi enam peraturan, dari UU 13/2003 sampai UU 27/2026, yang sudah [dicocokkan dengan PDF resmi](docs/DATA_QUALITY.md). Jawaban hanya memakai aturan yang berlaku pada tanggal kejadian, dan setiap kutipan diperiksa oleh kode. Pada 30 soal pengembangan, [33 dari 34 kutipan tepat, 6 jebakan ditolak semua, dan tidak ada soal sah yang ditolak](docs/ANSWERS.md). Ujian akhir dengan 86 soal lain belum dilakukan.

> **Ini alat informasi, bukan nasihat hukum.** Periksa naskah resmi atau tanyakan kepada ahlinya sebelum mengambil keputusan.

**[Buka demonya](https://algibran18.github.io/pasalkerja/)**: 19 pertanyaan dengan jawaban tersimpan untuk lima masa berlaku undang-undang, tanpa akun. Untuk bertanya bebas, [jalankan sendiri](#mencoba-sendiri).

![Halaman dengan pertanyaan, garis waktu undang-undang, jawaban, dan baris yang distabilo di PDF resmi](docs/images/ask.png)

## Masalahnya

Pada 28 Oktober 2026, UU 27/2026 menggantikan UU Ketenagakerjaan 2003 dan pasal-pasal ketenagakerjaan dalam UU Cipta Kerja. Batas kontrak kerja waktu tertentu, misalnya, berubah dari total lima tahun menjadi dua tahun ditambah paling banyak dua perpanjangan yang masing-masing paling lama satu tahun.

Jawaban yang benar pada September 2026 bisa keliru hari ini, sementara artikel lama di internet masih menjelaskan aturan lama. Model bahasa yang belajar dari artikel itu bisa menyebut aturan usang dengan yakin.

## Pembedanya

| Tujuan | Cara membuktikannya |
| --- | --- |
| **Sadar waktu** | Pertanyaan yang sama dijawab dengan aturan yang berlaku pada tanggal kejadian |
| **Terukur** | Pencarian kata kunci, semantik, dan gabungan dibandingkan dengan soal yang sama, dan kegagalannya diterbitkan |
| **Berani menolak** | Pertanyaan di luar cakupan peraturan ikut diuji, dan tingkat penolakannya dilaporkan |

## Cara kerjanya

```mermaid
flowchart LR
  Q["Pertanyaan dan tanggal"] --> R["Model menulis ulang<br>dengan istilah hukum"]
  R --> S["Cari pasal yang berlaku<br>pada tanggal itu"]
  S --> A["Model menjawab dengan kutipan,<br>atau menolak"]
  A --> C{"Kode menemukan semua<br>kutipan di naskahnya?"}
  C -- ya --> Y["Jawaban, dengan baris yang<br>distabilo di PDF resmi"]
  C -- tidak --> N["Ditolak"]
```

1. **Data.** Enam PDF resmi menjadi 1.851 potongan, satu per ayat (atau per pasal yang tidak berayat), lengkap dengan masa berlakunya. [Cara memeriksanya](docs/DATA_QUALITY.md).
2. **Pencarian.** Tanggal lebih dulu menyingkirkan aturan yang tidak berlaku. BGE-M3 lalu membandingkan makna pertanyaan dengan sisanya, di prosesor biasa. [Cara memilihnya](docs/SEARCH.md).
3. **Jawaban.** Gemini 3.5 Flash-Lite hanya melihat delapan pasal terdekat. Model menjawab dengan kutipan atau menolak, lalu kode biasa mencocokkan setiap kutipan kata demi kata. [Cara mengukurnya](docs/ANSWERS.md).
4. **Layanan.** FastAPI menyajikan jawaban dan halaman React. Prometheus dan Grafana menampilkan penolakan, waktu jawab, dan token. [Cara menjalankannya](docs/SERVICE.md).

## Keputusan penting

| Keputusan | Alasan |
| --- | --- |
| Mencari menurut makna, bukan kata kunci atau gabungan | Menemukan 21 dari 24 soal pengembangan. Kata kunci menemukan 13, gabungan 20 |
| Tanggal menyaring sebelum pencarian mengurutkan | Tanpa itu, hasil pertama sudah usang untuk 7 sampai 10 dari 24 soal |
| Tidak ada ambang skor untuk menolak | Skor soal sah dan jebakan bertumpang tindih, jadi ambang akan ikut menolak soal sah |
| Kutipan diperiksa kode, bukan model kedua | Hasilnya selalu sama dan tidak ada biayanya |
| Berkas, bukan basis data vektor | Mencari di 2.214 potongan teks hanya perlu sekitar 60 ms |
| Demo publik menampilkan jawaban tersimpan | Tetap gratis, dan pertanyaan pengunjung tidak keluar dari peramban |

## Kelemahan

- Jawaban bisa melewatkan suatu hak, dan pembaca tidak diberi tahu.
- Yang diperiksa kutipannya, bukan penjelasannya. Kutipan yang benar masih bisa dijelaskan dengan keliru.
- Peraturan menteri dan peraturan daerah belum ada, begitu juga putusan MK atas UU 13/2003 dari sebelum 2020.
- Soal ujinya ditulis Claude, yang juga membangun sistemnya, jadi pertanyaan nyata bisa lebih sulit. Jawabannya belum diperiksa ahli hukum.
- Tanggal harus diisi sendiri, karena tidak dibaca dari pertanyaan.

## Mencoba sendiri

Perlu [Git](https://git-scm.com) dan [uv](https://docs.astral.sh/uv/getting-started/installation/). uv mengunduh Python 3.12 bila belum ada.

```bash
git clone https://github.com/AlGibran18/pasalkerja.git
```

```bash
cd pasalkerja
```

```bash
uv sync
```

```bash
uv run pasalkerja --version
```

Cari pasal yang paling dekat dengan sebuah pertanyaan. Pemakaian pertama mengunduh model 570 MB dan menyiapkan indeks, sekitar dua menit:

```bash
uv run pasalkerja search "Kalau mau resign, harus bilang berapa lama sebelumnya?"
```

Tambahkan tanggal kejadian untuk mencari aturan pada hari itu. Bandingkan hasilnya dengan tanggal 2026-11-20:

```bash
uv run pasalkerja search "Berapa lama maksimal kontrak kerja, termasuk perpanjangannya?" --date 2025-03-03
```

Tambahkan `--ongoing` bila kontraknya masih berjalan. Aturan lama dan baru akan ditampilkan bersama, karena undang-undangnya tidak mengatur mana yang berlaku.

Untuk menjawab, perlu kunci Gemini gratis. Buat di [Google AI Studio](https://aistudio.google.com/apikey) tanpa menghubungkan penagihan, lalu isikan di `.env`:

```bash
cp .env.example .env
```

```bash
uv run --env-file .env pasalkerja ask "Kontrakku dibuat Maret 2025. Paling lama berapa tahun?" --date 2025-03-03
```

Pada tingkat gratis, Google memakai isi yang dikirim untuk memperbaiki produknya. Jangan menulis data pribadi.

Nyalakan [API, Prometheus, dan Grafana](docs/SERVICE.md) dengan [Docker](https://docs.docker.com/get-started/get-docker/). Penyalaan pertama perlu beberapa menit:

```bash
docker compose up --build --wait
```

Lalu buka http://localhost:8000, coba API-nya di http://localhost:8000/docs, dan lihat angkanya di http://localhost:3000.

Jalankan pemeriksaan yang sama dengan CI:

```bash
uv run ruff check .
```

```bash
uv run ruff format --check .
```

```bash
uv run mypy
```

```bash
uv run pytest
```

## Tahapan

| Tahap | Hasil | Status |
| --- | --- | --- |
| 0 | Fondasi proyek dan CI | Selesai |
| 1 | UU 27/2026 dan PP 35/2021 dipecah per pasal dan dicocokkan dengan PDF resmi | [Selesai](docs/DATA_QUALITY.md) |
| 2 | 116 soal uji dengan kunci jawaban yang sudah diperiksa | [Selesai](eval/README.md) |
| 3 | Perbandingan metode pencarian | [Selesai](docs/SEARCH.md) |
| 4 | Peraturan lama dan pencarian menurut tanggal | [Selesai](docs/SEARCH.md) |
| 5 | Jawaban berkutipan dan penolakan | [Selesai](docs/ANSWERS.md) |
| 6 | API dan pemantauan | [Selesai](docs/SERVICE.md) |
| 7 | Dashboard web dan demo publik | [Selesai](https://algibran18.github.io/pasalkerja/) |
| 8 | Evaluasi akhir dan versi 1.0 | Sedang dikerjakan |

Baca juga [rencana lengkap](docs/PLAN.md), [catatan kemajuan](docs/PROGRESS.md), dan [riwayat versi](CHANGELOG.md) (bahasa Inggris).

## Sumber

Naskah peraturan berasal dari publikasi resmi [JDIH Kemnaker](https://jdih.kemnaker.go.id/peraturan/detail/3126/undang-undang-nomor-27-tahun-2026). Batas kontrak di atas ada di Pasal 82 ayat (2) [UU 27/2026](https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf) dan Pasal 8 [PP 35/2021](https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf).

## Lisensi

Kode berlisensi [MIT](LICENSE). Halamannya memakai huruf Mona Sans (SIL Open Font License) dan TeX Gyre Bonum ([GUST Font License](web/src/fonts/GUST-FONT-LICENSE.txt)).
