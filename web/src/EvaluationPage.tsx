import { useState } from "react";
import { longDate } from "./dates";
import data from "./evaluation.json";
import { placeOf } from "./laws";

type Rate = { hits: number; total: number; low: number; high: number };
type Problems = { missed?: string[][]; extra?: string[]; refused?: boolean; answered?: boolean };
type Entry = Omit<(typeof data.questions)[number], "problems"> & { problems: Problems };

const QUESTIONS = data.questions as Entry[];
const RESULTS = "https://github.com/AlGibran18/pasalkerja/tree/main/eval/results";
const METHODS: Record<string, string> = {
  keyword: "Kata yang sama (BM25)",
  semantic: "Makna yang mirip (BGE-M3)",
  combined: "Keduanya digabung",
};
const MEASURES: Record<string, { name: string; about: string; limit?: "atas" }> = {
  "Recall@5": {
    name: "Pasal ditemukan",
    about: "Semua pasal yang dibutuhkan ada di lima hasil teratas (Recall@5)",
  },
  "Citation precision": {
    name: "Kutipan tepat",
    about: "Pasal yang dikutip memang ada di kunci jawaban",
  },
  "Correct refusals": {
    name: "Jebakan ditolak",
    about: "Soal yang tidak bisa dijawab dari koleksi ini",
  },
  "Wrong refusals": {
    name: "Soal sah ikut ditolak",
    about: "Seharusnya dijawab. Makin kecil makin baik",
    limit: "atas",
  },
};

const KINDS: Record<string, string> = {
  Langsung: "Satu aturan",
  "Sadar waktu": "Tergantung tanggal",
  Gabungan: "Beberapa aturan",
  Jebakan: "Jebakan",
};

const percent = (value: number) => `${Math.round(value * 100)}%`;
const decimal = (value: number) =>
  value.toLocaleString("id-ID", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const count = ({ hits, total }: Rate) => `${hits} dari ${total}`;
const best = data.search.reduce((a, b) => (b.rate.hits > a.rate.hits ? b : a));
const measure = (name: string) => data.measures.find((entry) => entry.name === name)?.final;
const failed = (entry: Entry) => Object.keys(entry.problems).length > 0 || entry.note !== "";

/** A share as a point, its 95% interval as a line, and the target as a notch. */
function Scale(props: { runs: Rate[]; target?: number; strong?: boolean }) {
  return (
    <div className={props.strong ? "scale strong" : "scale"} aria-hidden="true">
      {props.runs.map((run, i) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: the runs keep their order
        <div className="run" key={i}>
          <i
            className="interval"
            style={{ left: percent(run.low), width: `${100 * (run.high - run.low)}%` }}
          />
          <i className="point" style={{ left: `${(100 * run.hits) / run.total}%` }} />
        </div>
      ))}
      {props.target !== undefined && (
        <i className="target" style={{ left: percent(props.target) }} />
      )}
    </div>
  );
}

const Axis = () => (
  <div className="axis" aria-hidden="true">
    {[0, 25, 50, 75, 100].map((value) => (
      <span key={value} style={{ left: `${value}%` }}>
        {value}%
      </span>
    ))}
  </div>
);

export function EvaluationPage() {
  const recall = measure("Recall@5");
  const traps = measure("Correct refusals");
  const failures = QUESTIONS.filter(failed);
  if (!recall || !traps) return null;
  return (
    <main className="report">
      <div className="band">
        <h1>
          {count(recall)} soal mendapat semua pasal yang dibutuhkan. {count(traps)} jebakan ditolak.
        </h1>
        <p className="lead">
          Ini ujian akhir dengan {QUESTIONS.length} soal yang tidak pernah dipakai saat program
          dibuat. Aturannya ditetapkan lebih dulu, lalu ujiannya dijalankan satu kali. Soalnya
          ditulis asisten AI, yang juga membangun programnya, jadi pertanyaan nyata bisa lebih
          sulit.
        </p>
      </div>

      <section>
        <div>
          <h2>
            Mencari menurut makna menemukan {best.rate.hits} soal. Mencari kata yang sama hanya{" "}
            {data.search.find((entry) => entry.method === "keyword")?.rate.hits}.
          </h2>
          <p>
            Orang bilang “resign”, undang-undang menulis “pengunduran diri”. Karena itu PasalKerja
            mencari menurut makna. Di sini pertanyaannya dicari apa adanya, tanpa bantuan model
            bahasa.
          </p>
        </div>
        <div>
          {data.search.map((entry) => (
            <div className="row" key={entry.method}>
              <h3>{METHODS[entry.method]}</h3>
              <p>
                {Object.entries(entry.kinds)
                  .map(([kind, [hits, total]]) => `${KINDS[kind]} ${hits}/${total}`)
                  .join(", ")}
              </p>
              <strong>
                {count(entry.rate)}
                <small>
                  {percent(entry.rate.low)} sampai {percent(entry.rate.high)}
                </small>
              </strong>
              <Scale runs={[entry.rate]} strong={entry === best} />
            </div>
          ))}
          <Axis />
          <p className="legend">
            Titik adalah hasilnya. Garis adalah rentang 95%: karena soalnya sedikit, angka yang
            sebenarnya bisa berada di mana saja di sepanjang garis itu.
          </p>
        </div>
      </section>

      <section>
        <div>
          <h2>Semua target tercapai, tapi belum terbukti.</h2>
          <p>
            Setiap rentangnya masih menyentuh sisi yang gagal dari target. Keempat angkanya juga
            lebih rendah mutunya daripada di soal pengembangan, yang dipakai saat program dibuat.
          </p>
        </div>
        <div>
          {data.measures.map(({ name, target, final, development }) => (
            <div className="row" key={name}>
              <h3>{MEASURES[name]?.name}</h3>
              <p>{MEASURES[name]?.about}</p>
              <strong>
                {count(final)}
                <small>
                  target {MEASURES[name]?.limit ? "paling banyak" : "paling sedikit"}{" "}
                  {percent(target)}
                </small>
              </strong>
              <Scale runs={[final, development]} target={target} />
            </div>
          ))}
          <Axis />
          <p className="legend">
            Baris atas ujian akhir, baris bawah {data.development} soal pengembangan. Garis tegak
            adalah target.
          </p>
        </div>
      </section>

      <section>
        <div>
          <h2>
            {data.reading.right} dari {data.reading.valid} soal sah dijawab benar dan lengkap.
          </h2>
          <p>
            Ini hasil membaca setiap jawaban di samping kuncinya, bukan hitungan otomatis. Yang
            membaca asisten AI, belum ahli hukum.
          </p>
        </div>
        <ul className="weak">
          <li>
            <b>{data.reading.incomplete} kurang lengkap.</b> Bagian yang disebut benar, tetapi ada
            yang terlewat. Tiga di antaranya mengatakan sendiri apa yang tidak ditemukan.
          </li>
          <li>
            <b>{data.reading.wrong} salah.</b> Kontrak November 2026 dijawab dengan PP 35/2021,
            padahal UU 27/2026 sudah berlaku.
          </li>
          <li>
            <b>{data.reading.refused} ditolak,</b> padahal seharusnya dijawab.
          </li>
        </ul>
      </section>

      <Times />

      <section>
        <div>
          <h2>{failures.length} soal bermasalah, termasuk yang jawabannya hanya kurang lengkap.</h2>
          <p>
            Yang ditandai kuning dihitung otomatis dari pasalnya. Catatan ditulis saat jawabannya
            dibaca.
          </p>
        </div>
        <ul className="failures">
          {failures.map((entry) => (
            <li key={entry.id}>
              <h3>{entry.question}</h3>
              <Detail entry={entry} />
            </li>
          ))}
        </ul>
      </section>

      <section>
        <div>
          <h2>Semua soal dan jawabannya.</h2>
          <p>
            Buka satu soal untuk membandingkan jawabannya dengan kunci. Berkas aslinya ada di{" "}
            <a href={RESULTS}>GitHub</a>.
          </p>
        </div>
        <div>
          {QUESTIONS.map((entry) => (
            <details key={entry.id}>
              <summary>
                <span>{entry.question}</span>
                <span>{outcome(entry)}</span>
              </summary>
              <Detail entry={entry} />
            </details>
          ))}
        </div>
      </section>
    </main>
  );
}

function outcome(entry: Entry): string {
  if (failed(entry)) return "Bermasalah";
  return entry.trap ? "Ditolak" : "Pasal lengkap";
}

function describe({ missed, extra, refused, answered }: Problems): string[] {
  return [
    ...(missed ?? []).map(
      (group) => `${group.map(placeOf).join(" atau ")} tidak masuk lima hasil teratas`,
    ),
    ...(extra ?? []).map((id) => `Mengutip ${placeOf(id)}, yang tidak ada di kunci`),
    ...(refused ? ["Menolak soal yang seharusnya dijawab"] : []),
    ...(answered ? ["Menjawab soal yang seharusnya ditolak"] : []),
  ];
}

function Detail({ entry }: { entry: Entry }) {
  return (
    <dl>
      <dt>Kunci</dt>
      <dd>
        {entry.key}
        <small>
          {KINDS[entry.kind]}
          {entry.trap && `: ${entry.trap.toLowerCase()}`}. Tanggal kejadian {longDate(entry.date)}
        </small>
      </dd>
      <dt>Jawaban</dt>
      <dd>
        {describe(entry.problems).map((problem) => (
          <p key={problem}>
            <mark>{problem}</mark>
          </p>
        ))}
        {entry.text}
        {entry.note && <p>Catatan: {entry.note}</p>}
        <small>
          {entry.refused ? "Ditolak" : [...new Set(entry.cited.map(placeOf))].join(", ")}.{" "}
          {decimal(entry.seconds)} detik
        </small>
      </dd>
    </dl>
  );
}

const BIN = 0.5; // seconds

/** Every answer is one dot. Dots with about the same time are stacked. */
function Times() {
  const [shown, setShown] = useState("");
  const all = QUESTIONS.map((entry) => entry.seconds);
  const slowest = Math.max(...all);
  const end = Math.ceil(slowest / 2) * 2;
  const median = data.median_seconds;
  const stacks = new Map<number, number>();
  const counts = new Map<number, number>();
  for (const seconds of all) {
    const bin = Math.floor(seconds / BIN);
    counts.set(bin, (counts.get(bin) ?? 0) + 1);
  }
  // Room for the highest stack, and above it for the label of the median.
  const room = Math.max(...counts.values()) * 13 + 26;
  const ticks = Array.from({ length: end / 2 + 1 }, (_, i) => i * 2);
  return (
    <section>
      <div>
        <h2>Separuh jawaban selesai dalam {decimal(median)} detik.</h2>
        <p>
          Yang paling lama {decimal(slowest)} detik. Ini waktu model bahasanya saja, tanpa antre
          saat layanan Google sedang ramai.
        </p>
      </div>
      <div>
        <div
          className="times"
          role="img"
          aria-label={`${QUESTIONS.length} jawaban, waktu tengah ${decimal(median)} detik`}
        >
          <div className="dots" style={{ height: `${room}px` }}>
            {QUESTIONS.map(({ id, question, seconds }) => {
              const bin = Math.floor(seconds / BIN);
              const height = stacks.get(bin) ?? 0;
              stacks.set(bin, height + 1);
              return (
                <i
                  key={id}
                  style={{
                    left: `${(100 * (bin + 0.5) * BIN) / end}%`,
                    bottom: `${height * 13}px`,
                  }}
                  onPointerEnter={() => setShown(`${decimal(seconds)} detik: ${question}`)}
                  onPointerLeave={() => setShown("")}
                />
              );
            })}
            <b style={{ left: `${(100 * median) / end}%` }}>
              <span>tengah {decimal(median)}</span>
            </b>
          </div>
        </div>
        <div className="axis" aria-hidden="true">
          {ticks.map((value) => (
            <span key={value} style={{ left: `${(100 * value) / end}%` }}>
              {value}
            </span>
          ))}
        </div>
        <p className="legend">
          {shown || "Satu titik satu jawaban, dalam detik. Arahkan ke titik untuk melihat soalnya."}
        </p>
      </div>
    </section>
  );
}
