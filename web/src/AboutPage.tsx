import sources from "../../data/raw/sources.json";
import { longDate } from "./dates";
import { DEMO } from "./demo";
import { NEW_LAW } from "./laws";

const LAWS = [...sources].sort((a, b) => b.effective_from.localeCompare(a.effective_from));
const READ =
  LAWS.map((law) => law.downloaded_on)
    .sort()
    .at(-1) ?? "";
const REPOSITORY = "https://github.com/AlGibran18/pasalkerja";

export function AboutPage() {
  return (
    <main className="report">
      <div className="band">
        <h1>Aturan kerja berubah. Jawabannya tergantung kapan kejadiannya.</h1>
        <p className="lead">
          Pada {longDate(NEW_LAW.from)}, {NEW_LAW.name} menggantikan aturan ketenagakerjaan yang
          lama. PasalKerja mencari aturan yang berlaku pada tanggal kejadianmu, lalu menunjukkan
          kalimatnya di naskah resmi.
        </p>
      </div>

      <section>
        <div>
          <h2>Cara kerjanya</h2>
        </div>
        <ol className="how">
          <li>
            <h3>Mencari</h3>
            <p>
              Model bahasa menulis ulang pertanyaanmu dengan istilah hukum. Program lalu mencari
              ketentuan yang maknanya paling dekat, hanya di antara yang berlaku pada tanggal
              kejadian.
            </p>
          </li>
          <li>
            <h3>Menjawab</h3>
            <p>
              Delapan ketentuan terdekat diberikan ke model bahasa. Model menjawab dari situ dengan
              kutipan, atau menolak kalau dasarnya tidak cukup.
            </p>
          </li>
          <li>
            <h3>Memeriksa</h3>
            <p>
              Kode biasa, bukan model, mencocokkan setiap kutipan kata demi kata dengan bunyi
              aturannya. Satu saja tidak cocok, seluruh jawabannya ditahan.
            </p>
          </li>
        </ol>
      </section>

      <section>
        <div>
          <h2>Isinya {LAWS.length} peraturan</h2>
          <p>
            Semua diambil dari JDIH Kementerian Ketenagakerjaan pada {longDate(READ)}. Perubahan
            sesudah tanggal itu belum masuk. Putusan Mahkamah Konstitusi 168/PUU-XXI/2023 sudah
            dimuat.
          </p>
        </div>
        <ul className="laws">
          {LAWS.map((law) => (
            <li key={law.id}>
              <h3>
                <a href={law.url} target="_blank" rel="noreferrer">
                  {law.regulation}
                </a>
              </h3>
              <p>
                {law.title}
                {law.amending_article &&
                  `. Hanya bagian yang mengubah UU 13/2003 (Pasal ${law.amending_article})`}
              </p>
              <p>
                {law.effective_to
                  ? `${longDate(law.effective_from)} sampai ${longDate(law.effective_to)}`
                  : `Sejak ${longDate(law.effective_from)}`}
                {law.status === "conditional" && `. ${law.status_note}`}
              </p>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <div>
          <h2>Yang belum bisa</h2>
        </div>
        <ul className="weak">
          <li>
            <b>Jawaban bisa kurang lengkap.</b> Misalnya hanya menyebut ganti rugi, padahal ada hak
            lain. Kamu tidak diberi tahu kalau ada yang terlewat.
          </li>
          <li>
            <b>Aturan lama kadang masih terpilih.</b> Di ujian akhir, satu soal tentang kontrak
            November 2026 dijawab dengan PP 35/2021, padahal UU 27/2026 sudah berlaku.
          </li>
          <li>
            <b>Yang diperiksa kutipannya, bukan penjelasannya.</b> Kutipan yang benar masih bisa
            diartikan keliru, dan hitungan di jawaban tidak diperiksa.
          </li>
          <li>
            <b>Banyak aturan belum ada.</b> Peraturan menteri, peraturan daerah, dan perjanjian di
            perusahaanmu tidak termasuk. Batas waktu THR, misalnya, tidak bisa dijawab.
          </li>
          <li>
            <b>Sebagian putusan lama belum dimuat.</b> Putusan Mahkamah Konstitusi atas UU 13/2003
            dari sebelum 2020 belum masuk.
          </li>
          <li>
            <b>Tanggal tidak dibaca dari pertanyaan.</b> Isi sendiri di kolom tanggal kejadian.
          </li>
        </ul>
      </section>

      <section>
        <div>
          <h2>Sebelum dipakai</h2>
        </div>
        <div className="weak">
          <p>
            <b>Ini alat informasi, bukan nasihat hukum.</b> Baca naskah resminya, dan tanyakan ke
            dinas ketenagakerjaan, serikat pekerja, atau ahli hukum sebelum mengambil keputusan.
          </p>
          {DEMO ? (
            <p>
              <b>Ini versi demo.</b> Jawabannya ditulis model bahasa lebih dulu lalu disimpan. Satu
              jawaban dipakai untuk semua tanggal selama aturannya tidak berubah.
            </p>
          ) : (
            <p>
              <b>Jangan menulis nama atau data pribadi.</b> PasalKerja tidak menyimpan pertanyaanmu,
              tetapi pertanyaannya dikirim ke Google, yang memakainya untuk memperbaiki produknya.
            </p>
          )}
          <p>
            Dibuat oleh Al Gibran sebagai proyek terbuka. <a href={REPOSITORY}>Lihat kodenya</a>.
          </p>
        </div>
      </section>
    </main>
  );
}
