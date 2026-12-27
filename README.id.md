<p align="center">
  <img src="docs/images/banner.id.png" alt="PasalKerja. Kontrak kerja paling lama berapa tahun? Pada 3 Maret 2025, total lima tahun. Pada 20 Desember 2026, dua tahun ditambah paling banyak dua perpanjangan satu tahun.">
</p>

<p align="center">
  <a href="https://algibran18.github.io/pasalkerja/"><img src="https://img.shields.io/badge/demo-buka-111111" alt="demo: buka"></a>
  <a href="https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml"><img src="https://github.com/AlGibran18/pasalkerja/actions/workflows/ci.yml/badge.svg?branch=main" alt="Status tes"></a>
  <a href="https://github.com/AlGibran18/pasalkerja/releases/latest"><img src="https://img.shields.io/github/v/release/AlGibran18/pasalkerja?color=111111&amp;label=rilis" alt="Rilis terbaru"></a>
  <img src="https://img.shields.io/badge/python-3.12-111111" alt="Python 3.12">
  <a href="LICENSE"><img src="https://img.shields.io/badge/lisensi-MIT-111111" alt="Lisensi MIT"></a>
</p>

**PasalKerja** menjawab pertanyaan tentang hukum ketenagakerjaan Indonesia. Sistem hanya memakai aturan yang berlaku pada tanggal kejadian, mengutip pasalnya, menandai barisnya di PDF resmi, dan menolak bila peraturan yang dimilikinya tidak memuat jawabannya.

**[Buka demonya](https://algibran18.github.io/pasalkerja/)** untuk mencoba 19 pertanyaan dengan jawaban tersimpan untuk lima masa berlaku undang-undang, tanpa akun. Untuk bertanya bebas, [jalankan sendiri](#mencoba-sendiri).

[Hasil](#hasil) · [Cara kerjanya](#cara-kerjanya) · [Keputusan penting](#keputusan-penting) · [Kelemahan](#kelemahan) · [Mencoba sendiri](#mencoba-sendiri) · [Dokumentasi](#dokumentasi) · [English](README.md)

![Rekaman demo: tanggal diganti dari Maret 2025 ke Desember 2026 dan jawabannya ikut berubah, lalu pertanyaan tanpa dasar hukum ditolak](docs/images/demo.id.gif)

[Rekaman lengkapnya](docs/demo.id.mp4) berdurasi 53 detik dan berketerangan.

> **Ini alat informasi, bukan nasihat hukum.** Periksa naskah resmi atau tanyakan kepada ahlinya sebelum mengambil keputusan.

## Sekilas

| | |
| --- | --- |
| **Hasil** | 48 dari 56 jawaban benar dan lengkap, dan 28 dari 30 jebakan ditolak, dalam satu ujian akhir dengan soal terkunci |
| **Data** | Enam peraturan, dari UU 13/2003 sampai UU 27/2026, menjadi 1.851 potongan bertanggal yang [dicocokkan dengan PDF resmi](docs/DATA_QUALITY.md) |
| **Pencarian** | BGE-M3 menurut makna, di prosesor biasa, setelah tanggal menyingkirkan aturan yang tidak berlaku |
| **Jawaban** | Gemini 3.5 Flash-Lite, dan setiap kutipan dicocokkan kata demi kata oleh kode biasa |
| **Layanan** | FastAPI, halaman React, Docker Compose, Prometheus, dan Grafana |
| **Kelemahan utama** | Soalnya ditulis asisten AI yang juga membangun sistemnya, dan jawabannya belum diperiksa ahli hukum |

## Masalahnya

Pada 28 Oktober 2026, UU 27/2026 menggantikan UU Ketenagakerjaan 2003 dan pasal-pasal ketenagakerjaan dalam UU Cipta Kerja. Batas kontrak kerja waktu tertentu, misalnya, berubah dari total lima tahun menjadi dua tahun ditambah paling banyak dua perpanjangan yang masing-masing paling lama satu tahun.

Jawaban yang benar pada September 2026 bisa keliru hari ini, sementara artikel lama di internet masih menjelaskan aturan lama. Model bahasa yang belajar dari artikel itu bisa menyebut aturan usang dengan yakin.

![Pertanyaan yang sama pada 3 Maret 2025 dan 26 Desember 2026, dengan jawaban dan pasal yang berbeda](docs/images/compare.png)

## Hasil

Ujian akhir menanyakan 86 soal satu kali. Soalnya dikunci sebelum pencariannya dibuat, dan [aturannya ditetapkan lebih dulu](eval/README.md#the-final-evaluation).

| Ukuran | Hasil | Rentang 95% | Target |
| --- | ---: | --- | ---: |
| Semua pasal yang dibutuhkan ada di lima hasil teratas | 50/56 (89%) | 79% sampai 95% | 85% |
| Kutipan yang ada di kunci jawaban | 74/80 (92%) | 85% sampai 97% | 90% |
| Jebakan yang ditolak | 28/30 (93%) | 79% sampai 98% | 80% |
| Soal sah yang ikut ditolak | 2/56 (4%) | 1% sampai 12% | paling banyak 10% |

Semua target tercapai, tetapi belum terbukti, karena setiap rentangnya masih melewati target. Soalnya ditulis asisten AI, yang juga membangun sistemnya, jadi pertanyaan nyata bisa lebih sulit.

Setelah dibaca di samping kuncinya, 48 dari 56 jawaban benar dan lengkap, 5 kurang lengkap, 1 salah, dan 2 berupa penolakan. [Kegagalannya diuraikan satu per satu](docs/ANSWERS.md#what-fails) (bahasa Inggris).

Pencariannya saja, sebelum pertanyaan ditulis ulang oleh model:

| Cara | Ditemukan |
| --- | ---: |
| Kata kunci (BM25) | 31/56 (55%) |
| **Makna (BGE-M3)** | **47/56 (84%)** |
| Gabungan keduanya | 39/56 (70%) |

![Empat ukuran di ujian akhir, masing-masing dengan rentang dan targetnya](docs/images/evaluation.png)

Baris atas adalah ujian akhir, baris bawah 30 soal pengembangan, dan garis tegak adalah target.

Satu perintah menyusun ulang angka ini dari jawaban yang tersimpan, tanpa kunci API:

```bash
uv run python -m pasalkerja.evaluation.summary
```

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

## Mutu pengerjaan

- **Tes.** CI menjalankan lebih dari 450 tes Python dan 30 tes browser pada setiap perubahan, setelah memasang semuanya dari nol.
- **Hasil bisa diulang.** CI menyusun ulang angka yang diterbitkan dari jawaban tersimpan dan gagal bila ada yang berubah. Perbandingan metode pencarian juga diulang.
- **Petunjuk yang berfungsi.** Sebuah tes memastikan CI menjalankan setiap perintah di bagian Mencoba sendiri, kecuali yang memerlukan kunci API.
- **Seluruh sistem.** CI menyalakan semua layanan dengan Docker Compose dan memeriksa pemantauannya.
- **Aturan tetap.** Soal, target, dan aturan ujian akhir sudah ada di repo sebelum ujiannya dijalankan.

<details>
<summary><b>Pemantauan</b>: penolakan, waktu jawab, dan token di Grafana</summary>

![Dashboard Grafana dengan jawaban menurut hasilnya, tingkat penolakan, waktu jawab, dan harga](docs/images/grafana.png)

</details>

## Kelemahan

- Aturan lama kadang masih terpilih. Di ujian akhir, kontrak November 2026 dijawab dengan PP 35/2021, padahal UU 27/2026 sudah berlaku.
- Jumlah pesangon bisa tidak ditemukan, karena perlu dua pasal sekaligus. Itu terjadi dua kali di ujian akhir.
- Jawaban bisa melewatkan suatu hak, dan pembaca tidak diberi tahu.
- Yang diperiksa kutipannya, bukan penjelasannya. Kutipan yang benar masih bisa dijelaskan dengan keliru.
- Peraturan menteri dan peraturan daerah belum ada, begitu juga putusan MK atas UU 13/2003 dari sebelum 2020.
- Soal ujinya ditulis asisten AI, yang juga membangun sistemnya, jadi pertanyaan nyata bisa lebih sulit. Jawabannya belum diperiksa ahli hukum.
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

<details>
<summary><b>Jalankan pemeriksaan yang sama dengan CI</b></summary>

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

</details>

## Dokumentasi

| Topik | Panduan (bahasa Inggris, kecuali yang ditandai) |
| --- | --- |
| Data | [Sumber](data/README.md) · [Cara memeriksa teksnya](docs/DATA_QUALITY.md) |
| Pencarian | [Perbandingan metode dan pencarian menurut tanggal](docs/SEARCH.md) |
| Jawaban | [Kutipan, penolakan, dan semua kegagalan di ujian akhir](docs/ANSWERS.md) |
| Soal uji | [Cara menulis dan menguncinya](eval/README.md) |
| Layanan | [API, Docker, dan pemantauan](docs/SERVICE.md) |
| Proyek | [Riwayat versi](CHANGELOG.md) · [Rencana](docs/PLAN.md) dan [catatan kemajuan](docs/PROGRESS.md), keduanya bahasa Indonesia |

## Sumber

Naskah peraturan berasal dari publikasi resmi [JDIH Kemnaker](https://jdih.kemnaker.go.id/peraturan/detail/3126/undang-undang-nomor-27-tahun-2026). Batas kontrak di atas ada di Pasal 82 ayat (2) [UU 27/2026](https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf) dan Pasal 8 [PP 35/2021](https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf).

## Lisensi

Kode berlisensi [MIT](LICENSE). Halamannya memakai huruf Mona Sans (SIL Open Font License) dan TeX Gyre Bonum ([GUST Font License](web/src/fonts/GUST-FONT-LICENSE.txt)).

Dibuat oleh [Al Gibran](https://github.com/AlGibran18).
