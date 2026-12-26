# PasalKerja: rencana dan aturan pengerjaan

Baca file ini sampai habis di awal setiap sesi. Lalu baca `docs/PROGRESS.md` untuk mengetahui tahap yang sedang berjalan.

- **Pemilik proyek:** Al Gibran (GitHub `AlGibran18`), mahasiswa Teknik Informatika Universitas Brawijaya, fokus AI/ML engineering
- **Tujuan:** proyek portofolio yang matang dan meyakinkan bagi pembaca IT
- **Repo:** `AlGibran18/pasalkerja`, publik, lisensi MIT
- **Bahasa:** bicara dengan Al dalam bahasa Indonesia santai. Kode, commit, dan PR dalam bahasa Inggris. README utama berbahasa Inggris, dengan `README.id.md` berbahasa Indonesia.
- **Tenggat:** tidak ada. Mutu lebih penting daripada cepat selesai.

## 1. Proyek ini apa

Asisten tanya-jawab hukum ketenagakerjaan Indonesia. Pengguna mengetik pertanyaan dan, bila perlu, tanggal kejadian. Sistem mencari pasal yang relevan, menjawab dengan kutipan pasal, atau menolak bila dasarnya tidak ada.

Tiga pembeda yang harus terlihat di hasil akhir:

1. **Sadar waktu.** Pertanyaan yang sama bisa punya jawaban berbeda sebelum dan sesudah UU 27/2026 berlaku.
2. **Terukur.** README memuat tabel perbandingan metode pencarian beserta kegagalannya.
3. **Berani menolak.** Pertanyaan jebakan diuji, dan tingkat penolakannya dilaporkan.

Ketiganya ditampilkan di dashboard web yang rapi dan profesional (Tahap 7).

Tampilkan selalu keterangan bahwa ini alat informasi, bukan nasihat hukum.

### Posisinya di portofolio Al

| Proyek | Yang sudah ditunjukkan |
| --- | --- |
| `jakarta-pm25-forecasting-mlops` | XGBoost deret waktu, DVC, MLflow, drift, dashboard publik |
| `MachineGuard-AI` | XGBoost data tabel, SHAP, rilis bertahap, rollback |
| `Panenku` | Backend Kotlin dan Spring Boot, PostgreSQL |
| `satria-gambut` | Game simulasi 3D dengan Godot |

PasalKerja mengisi yang belum ada: LLM, pencarian semantik, dan evaluasi sistem bahasa. Pertahankan ciri Al di proyek sebelumnya: diuji jujur, dan kelemahannya ditulis terbuka.

## 2. Cara kerja dengan Al

**Kamu mengerjakan semuanya. Al hanya melihat paparan, lalu menyetujui atau meminta revisi.**

Siklus setiap tahap:

1. **Paparkan rencana tahap** sebelum menulis kode: apa yang dibuat, alasannya, hasil yang akan terlihat, dan kemungkinan kendala.
2. **Berhenti dan tunggu.** Lanjut hanya setelah Al menulis "ACC", "setuju", atau "lanjut".
3. **Kerjakan** sampai semua syarat lulus tahap itu terpenuhi.
4. **Paparkan hasil** dengan format di bawah, sekaligus rencana tahap berikutnya.
5. **Berhenti dan tunggu lagi.** Satu ACC berarti dua hal: PR tahap ini boleh di-merge, dan tahap berikutnya boleh dimulai.
6. **Cek ulang sebelum mulai tahap baru.** Pasang proyek dari salinan bersih, jalankan semua tes, coba masukan yang aneh, dan baca ulang kodenya. Perbaiki yang salah dan laporkan ke Al sebelum menambah fitur.

Bila Al meminta revisi, perbaiki lalu paparkan lagi. Jangan mengerjakan tahap berikutnya sambil menunggu.

### Format paparan hasil

- **Hasil:** satu atau dua kalimat
- **Bukti:** angka, contoh nyata, tautan PR, dan status CI
- **Kelemahan:** apa yang belum beres atau masih meragukan
- **Yang perlu Al periksa:** hanya bila memang ada
- **Penjelasan untuk wawancara:** dua sampai empat kalimat tentang keputusan teknis penting dan alasannya
- **Tahap berikutnya:** rencana singkat
- Tutup dengan: "ACC untuk merge dan lanjut ke Tahap N?"

Pakai bahasa yang mudah dipahami. Jelaskan istilah baru saat pertama kali muncul.

### Yang butuh persetujuan tersendiri

ACC tahap tidak mencakup hal berikut. Tanyakan secara terpisah:

- Layanan berbayar atau yang meminta kartu kredit
- Pilihan LLM dan anggaran bulanannya. Anggaran proyek ini nol, jadi hanya layanan gratis tanpa kartu kredit
- Membuat akun, memasang kunci API, atau deploy ke publik
- Menghapus data, menulis ulang riwayat Git, atau force push
- Mengubah target, set uji, atau ruang lingkup yang sudah disetujui

### Yang harus diperiksa Al sendiri

- **Kunci jawaban set uji** (Tahap 2). Semua angka bergantung padanya.
- **Sampel ketepatan kutipan** (Tahap 5 dan 8). LLM tidak boleh menjadi satu-satunya juri.

## 3. Aturan Git

Penulis commit adalah Al. Atur di repo ini:

```bash
git config user.name "Al Gibran"
git config user.email "<email akun GitHub Al>"
```

Al meminta commit dan PR tanpa baris atribusi tambahan. Pengaturan Claude Code untuk itu:

```json
{
  "attribution": {
    "commit": "",
    "pr": "",
    "sessionUrl": false
  }
}
```

Simpan di `~/.claude/settings.json`, atau gabungkan ke isi yang sudah ada. Di sesi cloud, pakai `.claude/settings.json` di repo. Sebelum setiap push, jalankan `git log origin/main..HEAD --format=full` dan pastikan penulis, committer, dan isi pesannya benar.

- **Branch:** satu per bagian tahap, misalnya `phase-1a/uu-27-2026-text`. Jangan commit langsung ke `main`, kecuali commit pertama repo.
- **Commit:** kecil dan berawalan `feat:`, `fix:`, `test:`, `docs:`, atau `chore:`. Contoh: `feat: split UU 27/2026 into articles`.
- **Pull request:** satu per bagian tahap, berisi tujuan, hasil, angka, cara mencoba, dan kelemahan.
- **Merge:** setelah CI hijau dan Al memberi ACC. Pakai merge commit, seperti di proyek sebelumnya.
- **Rilis:** `v0.x.0` setiap tahap selesai, `v1.0.0` setelah Tahap 8. Catat di `CHANGELOG.md`.
- **Tanggal commit:** apa adanya. Jangan dimundurkan atau disebar.
- **Rahasia:** kunci API hanya di `.env` yang masuk `.gitignore`. Sediakan `.env.example`.

## 4. Data

### Peraturan

| Peraturan | Status sejak 28 Oktober 2026 | Masuk di |
| --- | --- | --- |
| UU 27/2026 Pelindungan Ketenagakerjaan, 23 bab dan 313 pasal | Berlaku (Pasal 313) | Tahap 1 |
| PP 35/2021 tentang PKWT, alih daya, waktu kerja, dan PHK | Berlaku sepanjang tidak bertentangan (Pasal 310) | Tahap 1 |
| UU 13/2003 Ketenagakerjaan | Dicabut seluruhnya (Pasal 311) | Tahap 4 |
| UU 11/2020 Cipta Kerja, bagian ketenagakerjaan | Sudah digantikan sebelum UU 27/2026; perlu untuk kejadian lama | Tahap 4 |
| Perppu 2/2022 Cipta Kerja, bagian ketenagakerjaan | Sudah digantikan sebelum UU 27/2026; perlu untuk kejadian lama | Tahap 4 |
| UU 6/2023 Cipta Kerja, Pasal 80 huruf a dan Pasal 81 dalam lampiran | Bagian ini dicabut (Pasal 311) | Tahap 4 |
| PP 36/2021 Pengupahan, diubah PP 51/2023 dan PP 49/2025 | Perlu dicek | Setelah v1.0 |

> **Sudah diverifikasi ke naskah resmi** untuk UU 27/2026 dan PP 35/2021; hasilnya ada di [DATA_QUALITY.md](DATA_QUALITY.md). Masa berlaku UU 13/2003, UU 11/2020, Perppu 2/2022, dan UU 6/2023 juga sudah dicocokkan dengan PDF resminya di Tahap 4. Pasal 80 huruf a UU 6/2023 hanya menyebut UU yang diubah, jadi yang masuk data adalah Pasal 81. Status PP 36/2021 masih dari sumber sekunder.

Tempat mencari naskah resmi:

- UU 27/2026 (PDF): https://jdih.kemnaker.go.id/asset/data_puu/2026uu027.pdf
- PP 35/2021 (PDF): https://jdih.kemnaker.go.id/asset/data_puu/PP352021.pdf
- UU 27/2026: https://peraturan.bpk.go.id/Details/359755/uu-no-27-tahun-2026-pelindungan-ketenagakerjaan
- UU 27/2026: https://jdih.setneg.go.id/detailperaturan?jns=UU&no=27&thn=2026
- Peraturan lain: https://peraturan.bpk.go.id dan https://jdih.kemnaker.go.id

Bila situsnya tidak bisa dibuka, minta Al mengunduh PDF dan menaruhnya di `data/raw/`. Jangan mengganti naskah resmi dengan salinan dari blog.

Sumber sekunder yang sudah dibaca:

- https://regulasikerja.com/uu-pelindungan-ketenagakerjaan/
- https://www.callmylawyer.id/artikel/uu-pelindungan-ketenagakerjaan-2026
- https://kolabora.id/ruu-ketenagakerjaan-2026/ (ditulis sebelum UU bernomor)

### Hal yang harus dipastikan dari PDF

- **Tanggal pengundangan.** Sudah dipastikan: 28 Oktober 2026 (PDF halaman 128).
- **Lama PKWT.** Dulu paling lama 5 tahun termasuk perpanjangan (Pasal 8 PP 35/2021). Pasal 82 ayat (2) UU 27/2026 menetapkan 2 tahun, ditambah paling banyak dua perpanjangan yang masing-masing paling lama 1 tahun. Ini kandidat contoh utama untuk demo.
- **Aturan peralihan.** Pasal 300 sampai 306 (Bab XXII), ditambah Pasal 307 sampai 309 di bab penutup. Sudah dibaca: tidak ada aturan khusus untuk PKWT yang sedang berjalan.

### Bentuk data

Satu baris JSONL per ayat, atau per pasal bila tidak berayat:

| Kolom | Contoh |
| --- | --- |
| `id` | `uu-27-2026/pasal-82/ayat-2` |
| `regulation` | `UU 27/2026` |
| `chapter`, `article`, `paragraph` | bab, pasal, ayat |
| `text` | isi yang sudah dibersihkan |
| `elucidation` | Penjelasan pasal, terpisah dari isi |
| `effective_from`, `effective_to` | tanggal; `effective_to` kosong bila masih berlaku |
| `status`, `status_note` | misalnya berlaku bersyarat (PP 35/2021) atau maknanya diubah putusan MK, beserta alasannya |
| `source_page` | halaman PDF |
| `source_sha256` | sidik jari PDF asal |

### Data yang tidak dipakai sebagai kunci jawaban

`biznetgio/indonesia-law-qa-embeddings` di Hugging Face berasal dari artikel Hukumonline. Isinya bisa memakai aturan lama, dan izin artikel aslinya belum jelas.

## 5. Arsitektur

```mermaid
flowchart LR
    pdf["PDF resmi"] --> split["Pecah per pasal dan ayat"] --> index[("Indeks pasal<br/>dengan masa berlaku")]
    q["Pertanyaan<br/>+ tanggal kejadian"] --> search["Cari pasal<br/>BM25 + semantik"]
    index --> search
    search --> enough{"Bukti cukup?"}
    enough -- ya --> llm["LLM menulis<br/>hanya dari pasal itu"]
    enough -- tidak --> refuse["Tidak tahu,<br/>dengan alasannya"]
    llm --> check{"Kutipan cocok?"}
    check -- ya --> answer["Jawaban<br/>pasal + halaman PDF"]
    check -- tidak --> refuse
```

| Bagian | Pilihan awal |
| --- | --- |
| Bahasa | Python 3.12 |
| Baca PDF | Tesseract (OCR), karena teks bawaan PDF buruk; teks bawaan jadi pembanding lewat PyMuPDF |
| Penyimpanan | Berkas JSONL dan vektor di berkas. PostgreSQL + pgvector hanya bila datanya jauh lebih besar |
| Kata kunci | BM25 |
| Semantik | Model embedding multibahasa terbuka yang sanggup jalan di CPU |
| Gabungan | Reciprocal Rank Fusion; tidak dipakai karena kalah dari semantik saja di Tahap 3 |
| LLM | Gemini 3.5 Flash-Lite, tingkat gratis; lewat satu antarmuka agar mudah diganti |
| API dan tampilan | FastAPI dan React |
| Operasi | Docker Compose, GitHub Actions, Prometheus, Grafana |

Boleh diganti bila ada bukti yang lebih baik. Paparkan alasannya kepada Al dulu.

### Struktur repo awal

```text
pasalkerja/
├── .github/workflows/
├── data/raw/           # PDF resmi dan daftar sumber
├── data/processed/     # JSONL per ayat
├── docs/               # PLAN.md, PROGRESS.md, dan dokumen teknis
├── eval/               # soal pengembangan, soal terkunci, hasil
├── src/pasalkerja/
├── tests/
├── CHANGELOG.md
├── LICENSE
├── README.md
├── README.id.md
└── pyproject.toml
```

Tambah folder lain hanya saat dibutuhkan.

## 6. Set uji

116 soal, dengan 30 untuk pengembangan dan 86 terkunci:

| Jenis | Pengembangan | Terkunci | Contoh |
| --- | ---: | ---: | --- |
| Langsung | 15 | 35 | Berapa lama kontrak kerja boleh dibuat? |
| Sadar waktu | 6 | 14 | Berapa batas kontrak yang dibuat pada 2024? |
| Gabungan beberapa pasal | 3 | 7 | Kontrak diputus lebih awal, apa saja hak saya? |
| Jebakan | 6 | 30 | Berapa tarif pajak penghasilan karyawan? |

Tanggal kejadian berarti tanggal kontrak dibuat atau diperpanjang untuk soal kontrak, dan tanggal PHK untuk soal pesangon. Untuk lembur dan istirahat, artinya tanggal bekerja. Soal jebakan terkunci dinaikkan dari 14 menjadi 30 supaya rentang ketidakpastiannya lebih sempit.

Aturannya:

- Semua soal ditulis Claude, yang juga membangun sistemnya. Al memilih tidak menulis soal sendiri. Sebutkan keterbatasan ini setiap kali hasilnya dilaporkan.
- Tulis soal seperti orang awam bertanya. Jangan menyalin kata-kata pasal, karena itu membuat pencarian kata kunci tampak lebih hebat dari kenyataannya.
- Setiap soal menyimpan pasal jawaban, jawaban singkat, jenis, dan tanggal bila ada.
- Setelah Al menyetujui kunci jawaban, catat SHA-256 berkas 86 soal.
- Jangan memakai 86 soal untuk menyetel apa pun. Nilai satu kali di Tahap 8.
- Bila soal terkunci terbukti salah kunci, laporkan perbaikannya secara terbuka.

| Ukuran | Arti | Target awal |
| --- | --- | ---: |
| Recall@5 | Pasal yang benar masuk lima hasil teratas | ≥ 85% |
| Ketepatan kutipan | Pasal yang disebut mendukung jawaban | ≥ 90% |
| Penolakan benar | Jebakan yang ditolak | ≥ 80% |
| Penolakan keliru | Soal sah yang ikut ditolak | ≤ 10% |

Target boleh direvisi dengan persetujuan Al sebelum 86 soal dibuka. Setelah itu, laporkan hasil apa adanya. Sertakan rentang kepercayaan 95%, karena jumlah soalnya masih sedikit.

## 7. Tahapan

### Tahap 0: fondasi

- Struktur folder, `pyproject.toml`, linter, tes pertama, dan CI
- README awal: masalah, tiga pembeda, status, dan keterangan bukan nasihat hukum
- `docs/PLAN.md`, `docs/PROGRESS.md`, dan `CHANGELOG.md`

**Dipaparkan:** struktur repo dan README.
**Lulus bila:** CI hijau, dan proyek bisa dipasang dari nol dengan perintah di README.

### Tahap 1: data

- **1a.** Unduh PDF UU 27/2026 dan PP 35/2021; catat URL, tanggal unduh, dan SHA-256
- **1b.** Ambil teks dan perbaiki salah baca, misalnya "2O2l" menjadi "2021", dengan aturan yang dites
- **1c.** Pecah per pasal dan ayat; pisahkan Penjelasan karena nomor pasalnya berulang
- **1d.** Verifikasi bagian "Hal yang harus dipastikan dari PDF"

**Dipaparkan:** contoh pasal di samping halaman aslinya, daftar salah baca, dan hasil verifikasi.
**Lulus bila:** 313 pasal UU 27/2026 lengkap dan urut, tidak ada pasal kosong, dan 20 pasal acak cocok dengan PDF.

### Tahap 2: set uji

- Susun draf 116 soal beserta kunci jawabannya, termasuk soal sadar waktu
- Buat tampilan yang memudahkan Al memeriksa soal di samping bunyi pasal
- Buat skrip penilai

Kunci soal sadar waktu yang memakai aturan lama diverifikasi dari PDF resminya di tahap ini, walau peraturannya baru masuk indeks di Tahap 4.

**Dipaparkan:** seluruh soal dan kuncinya.
**Lulus bila:** Al sudah menyetujui kunci jawaban, dan sidik jari 86 soal tercatat.

### Tahap 3: pencarian

- Bangun BM25, semantik, dan gabungan
- Bandingkan pada soal pengembangan jenis langsung dan gabungan
- Tambahkan evaluasi ke CI: perubahan yang menurunkan Recall@5 ditolak

**Dipaparkan:** tabel angka, contoh yang berhasil, dan contoh yang gagal beserta sebabnya.
**Lulus bila:** ketiga metode dinilai dengan soal yang sama, dan metode terpilih punya alasan dari angka.

### Tahap 4: sadar waktu

- Tambahkan UU 13/2003 dan perubahannya dalam UU 11/2020, Perppu 2/2022, dan UU 6/2023, lengkap dengan masa berlaku
- Saring pasal menurut tanggal kejadian; tanpa tanggal, pakai aturan hari ini dan katakan begitu
- Perhatikan putusan MK 168/PUU-XXI/2023, yang mengubah makna sebagian pasal
- Bila aturan peralihannya tidak jelas, tampilkan kedua aturan dan katakan belum pasti
- Beri peringatan pada jawaban yang bersandar pada PP 35/2021

**Dipaparkan:** satu pertanyaan dengan dua tanggal dan dua jawaban.
**Lulus bila:** soal sadar waktu di set pengembangan mengambil versi yang tepat, atau kegagalannya dijelaskan.

### Tahap 5: jawaban

- Ajukan dua atau tiga pilihan LLM dengan harga terbaru, lalu tunggu keputusan Al
- LLM hanya boleh menjawab dari pasal yang ditemukan
- Pemeriksa kutipan memakai kode biasa: pasal yang disebut harus ada di hasil pencarian
- Ambang penolakan disetel pada soal pengembangan saja
- Uji masukan yang mencoba membelokkan instruksi

**Dipaparkan:** contoh jawaban, contoh penolakan, angka pengembangan, dan biaya per pertanyaan.
**Lulus bila:** target tercapai pada 30 soal pengembangan, atau Al menyetujui target yang direvisi.

### Tahap 6: layanan

- **6a.** API dengan batas permintaan dan pencatatan tanpa data pribadi
- **6b.** Docker Compose, Prometheus, dan Grafana: waktu jawab, biaya, dan tingkat penolakan

Grafana dipakai untuk operasional. Dashboard untuk pengunjung dibangun terpisah di Tahap 7.

**Dipaparkan:** contoh permintaan dan jawaban API, serta tangkapan layar Grafana.
**Lulus bila:** seluruh layanan menyala dengan satu perintah, dan tes API lulus di CI.

### Tahap 7: dashboard web

Ikuti bagian 8, "Arah desain dashboard".

- **7a.** Rancangan: dua arah visual yang benar-benar berbeda, masing-masing untuk halaman Tanya di laptop dan HP. Al memilih satu sebelum kode ditulis.
- **7b.** Halaman Tanya dan Bandingkan
- **7c.** Halaman Evaluasi dan Tentang
- **7d.** Demo publik di GitHub Pages dengan jawaban tersimpan. Al menyetujui ini karena server gratis yang cukup besar tidak ditemukan. Tidak ada pertanyaan bebas, jadi batas per pengunjung tidak diperlukan

**Dipaparkan:** dua rancangan, lalu tangkapan layar laptop dan HP, lalu tautan demo.
**Lulus bila:** orang lain bisa membuka demo tanpa akun; setiap kutipan bisa dibuka sampai bunyi pasalnya; semua angka berasal dari berkas hasil evaluasi; dan daftar periksa desain terpenuhi.

### Tahap 8: publikasi

- Nilai 86 soal terkunci satu kali, laporkan hasilnya, dan perbarui halaman Evaluasi
- Al memeriksa sampel ketepatan kutipan
- README lengkap: demo, tabel hasil, arsitektur, keputusan, kelemahan, dan cara menjalankan
- Rekaman demo singkat, studi kasus untuk `algibran-portfolio`, dan rilis `v1.0.0`
- Bahan wawancara: pertanyaan yang mungkin muncul dan jawabannya

**Dipaparkan:** angka akhir, daftar kegagalan, README, dan studi kasus.
**Lulus bila:** setiap angka di README bisa dihasilkan ulang dengan satu perintah.

## 8. Arah desain dashboard

Al ingin tampilan yang profesional, berkarakter, dan tidak terlihat seperti buatan AI. Acuannya adalah produk hukum dan data yang serius: bacaan jadi pusatnya, hiasan hampir tidak ada.

### Halaman

| Halaman | Isi | Yang dibuktikan |
| --- | --- | --- |
| Tanya | Pertanyaan, tanggal kejadian, jawaban, dan bunyi pasal di sampingnya. Klik kutipan untuk menyorot ayat dan membuka halaman PDF. | Jawaban bisa diperiksa |
| Bandingkan | Satu pertanyaan pada dua tanggal, dengan jawaban dan pasal berdampingan | Sadar waktu |
| Evaluasi | Recall@5 tiap metode dengan rentang 95%, ketepatan kutipan, penolakan benar dan keliru, waktu jawab, dan daftar soal yang gagal | Terukur dan jujur |
| Tentang | Cara kerja, sumber data, tanggal data, kelemahan, dan keterangan bukan nasihat hukum | Batas sistem |

Sebelum Tahap 8, halaman Evaluasi memakai hasil 30 soal pengembangan dan diberi label begitu.

Penolakan harus tampil sebagai hasil yang sah, bukan pesan error: jelaskan apa yang dicari dan mengapa dasarnya tidak cukup.

### Gaya

- **Huruf:** paling banyak dua keluarga. Satu yang enak untuk membaca teks pasal panjang, satu untuk antarmuka dan angka. Pilih dengan sengaja, bukan bawaan kerangka kerja.
- **Warna:** netral dengan satu aksen. Aksen hanya untuk kutipan, pilihan aktif, dan tindakan utama.
- **Tata letak:** kisi yang tegas, rata kiri, jarak konsisten. Garis tipis dan ruang kosong lebih diutamakan daripada kotak.
- **Grafik:** label langsung pada data, satuan jelas, tanpa hiasan. Judul grafik menyebut temuannya.
- **Gerak:** hanya untuk menunjukkan hubungan, misalnya dari kutipan ke ayatnya. Hormati `prefers-reduced-motion`.
- **Kata-kata:** bahasa Indonesia yang lugas dan spesifik. Tombol menyebut tindakannya.

### Yang dihindari

- Gradien ungu atau biru, efek kaca, bayangan berpendar, dan latar bercorak
- Emoji sebagai ikon, ikon bintang berkilau, dan label "AI-powered"
- Deretan kartu membulat yang seragam, atau tiga kartu fitur di bawah judul besar
- Slogan kosong, testimoni, logo mitra, atau angka yang tidak berasal dari evaluasi
- Tampilan bawaan pustaka komponen yang tidak diubah
- Meniru tampilan dashboard Al sebelumnya; proyek ini perlu punya wajah sendiri

### Daftar periksa desain

- [ ] Nyaman pada lebar 360, 768, dan 1440 piksel, tanpa geser ke samping
- [ ] Kontras memenuhi WCAG AA, dan semua fungsi bisa dipakai lewat keyboard
- [ ] Keadaan kosong, memuat, menolak, gagal, dan jawaban panjang sudah dirancang
- [ ] Halaman pertama langsung bisa dipakai bertanya dan punya contoh pertanyaan nyata
- [ ] Sudah dilihat lewat tangkapan layar sungguhan, lalu diperbaiki setidaknya satu putaran
- [ ] Tidak ada satu pun hal dari daftar "Yang dihindari"

## 9. Prinsip

- Jangan mengarang isi pasal, angka, atau hasil. Bila belum tahu, katakan.
- Laporkan hasil buruk sejelas hasil baik.
- Jalankan tes sebelum menyebut sesuatu selesai.
- Pilih solusi paling sederhana yang memenuhi syarat lulus.
- Periksa versi terbaru pustaka dan harga layanan dari sumber resmi, jangan dari ingatan.

## 10. Catatan kemajuan

Perbarui `docs/PROGRESS.md` di setiap PR, supaya sesi baru bisa langsung melanjutkan:

```markdown
# Progress

- Tahap sekarang: 0
- Status: menunggu ACC rencana | dikerjakan | menunggu ACC hasil
- PR terakhir:
- Keputusan Al:
- Masalah terbuka:
- Langkah berikutnya:
```
