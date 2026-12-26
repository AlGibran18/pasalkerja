import { useState } from "react";
import { longDate } from "./dates";
import data from "./evaluation.json";
import { placeOf } from "./laws";

type Rate = { hits: number; total: number; low: number; high: number };
type Problems = { missed?: string[][]; extra?: string[]; refused?: boolean; answered?: boolean };
type Run = { text: string; refused: boolean; cited: string[]; seconds: number; problems: Problems };
type Entry = Omit<(typeof data.questions)[number], "runs"> & { runs: Run[] };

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
const measure = (name: string) => data.measures.find((entry) => entry.name === name)?.runs[0];
const failed = (entry: Entry) => entry.runs.some((run) => Object.keys(run.problems).length > 0);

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
          Ini {QUESTIONS.length} soal pengembangan, yaitu soal yang juga dipakai saat program
          dibuat. Ujian akhir dengan {data.locked} soal lain belum dilakukan, jadi angkanya masih
          bisa turun.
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
          <h2>Semua target tercapai di soal ini, tapi belum terbukti.</h2>
          <p>
            Setiap soal dijawab dua kali, karena model bahasa tidak selalu menulis hal yang sama.
            Hampir semua rentangnya masih menyentuh sisi yang gagal dari target, jadi hasilnya bisa
            saja kebetulan.
          </p>
        </div>
        <div>
          {data.measures.map(({ name, target, runs }) => (
            <div className="row" key={name}>
              <h3>{MEASURES[name]?.name}</h3>
              <p>{MEASURES[name]?.about}</p>
              <strong>
                {runs.map(count).join(", lalu ")}
                <small>
                  target {MEASURES[name]?.limit ? "paling banyak" : "paling sedikit"}{" "}
                  {percent(target)}
                </small>
              </strong>
              <Scale runs={runs} target={target} />
            </div>
          ))}
          <Axis />
          <p className="legend">
            Baris atas percobaan pertama, baris bawah percobaan kedua. Garis tegak adalah target.
          </p>
        </div>
      </section>

      <Times />

      <section>
        <div>
          <h2>{failures.length} soal meleset di salah satu percobaan.</h2>
          <p>
            Dihitung otomatis dari pasalnya, bukan dari isi jawabannya. Jawaban bisa benar walau
            pasalnya kurang, dan sebaliknya.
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
  if (failed(entry)) return "Meleset";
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
      {entry.runs.map((run, i) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: the runs keep their order
        <div key={i}>
          <dt>Percobaan {i + 1}</dt>
          <dd>
            {describe(run.problems).map((problem) => (
              <p key={problem}>
                <mark>{problem}</mark>
              </p>
            ))}
            {run.text}
            <small>
              {run.refused ? "Ditolak" : [...new Set(run.cited.map(placeOf))].join(", ")}.{" "}
              {decimal(run.seconds)} detik
            </small>
          </dd>
        </div>
      ))}
    </dl>
  );
}

const BIN = 0.5; // seconds

/** Every answer is one dot. Dots with about the same time are stacked. */
function Times() {
  const [shown, setShown] = useState("");
  const all = QUESTIONS.flatMap((entry) => entry.runs.map((run) => run.seconds));
  const slowest = Math.max(...all);
  const end = Math.ceil(slowest / 2) * 2;
  const [first, second] = data.median_seconds;
  const ticks = Array.from({ length: end / 2 + 1 }, (_, i) => i * 2);
  return (
    <section>
      <div>
        <h2>
          Separuh jawaban selesai dalam {decimal(first ?? 0)} detik. Di percobaan kedua,{" "}
          {decimal(second ?? 0)} detik.
        </h2>
        <p>
          Yang paling lama {decimal(slowest)} detik. Ini waktu model bahasanya saja, tanpa antre
          saat layanan Google sedang ramai.
        </p>
      </div>
      <div>
        {data.median_seconds.map((median, run) => {
          const stacks = new Map<number, number>();
          return (
            <div
              className="times"
              // biome-ignore lint/suspicious/noArrayIndexKey: the runs keep their order
              key={run}
              role="img"
              aria-label={`Percobaan ${run + 1}: ${QUESTIONS.length} jawaban, waktu tengah ${decimal(median)} detik`}
            >
              <h3>Percobaan {run + 1}</h3>
              <div className="dots">
                {QUESTIONS.map((entry) => {
                  const seconds = entry.runs[run]?.seconds ?? 0;
                  const bin = Math.floor(seconds / BIN);
                  const height = stacks.get(bin) ?? 0;
                  stacks.set(bin, height + 1);
                  return (
                    <i
                      key={entry.id}
                      style={{
                        left: `${(100 * (bin + 0.5) * BIN) / end}%`,
                        bottom: `${height * 13}px`,
                      }}
                      onPointerEnter={() =>
                        setShown(`${decimal(seconds)} detik: ${entry.question}`)
                      }
                      onPointerLeave={() => setShown("")}
                    />
                  );
                })}
                <b style={{ left: `${(100 * median) / end}%` }}>
                  <span>tengah {decimal(median)}</span>
                </b>
              </div>
            </div>
          );
        })}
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
