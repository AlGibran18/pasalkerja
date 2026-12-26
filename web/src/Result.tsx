import { type ReactNode, useEffect, useRef, useState } from "react";
import type { Answer, Reviewed } from "./api";
import { longDate } from "./dates";
import { DEMO } from "./demo";
import { place } from "./laws";
import { Source } from "./Source";

const STORED = DEMO ? ". Jawaban tersimpan" : ". Contoh jawaban tersimpan";
const STEPS = ["Mencari pasal yang berlaku", "Menulis jawaban", "Mencocokkan kutipan"];

/** The steps are timed by the usual pace. The API does not report its progress. */
export function Waiting() {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setSeconds((count) => count + 1), 1000);
    return () => clearInterval(timer);
  }, []);
  const step = seconds < 3 ? 0 : seconds < 8 ? 1 : 2;
  return (
    <div role="status">
      <p className="caption">
        {seconds < 15
          ? "Biasanya sekitar 7 detik"
          : "Lebih lama dari biasanya. Modelnya sedang ramai, dan masih dicoba."}
      </p>
      <ol className="steps">
        {STEPS.map((name, i) => (
          <li key={name} className={i < step ? "done" : i === step ? "now" : ""}>
            {name}
          </li>
        ))}
      </ol>
    </div>
  );
}

export function Missing({ message }: { message: string }) {
  return (
    <div role="status">
      <p className="caption">Belum ada jawaban</p>
      <h2 className="answer">{message}</h2>
    </div>
  );
}

export function Failed({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div role="alert">
      <p className="caption">Belum ada jawaban</p>
      <h2 className="answer">{message}</h2>
      <button type="button" className="main" onClick={onRetry}>
        Coba lagi
      </button>
    </div>
  );
}

/** The provisions that were read before the program refused. */
export function Checked({ answer }: { answer: Answer }) {
  if (!answer.checked.length) {
    return (
      <p className="nothing">
        Tidak ada aturan di koleksi ini yang berlaku pada {longDate(answer.date)}.
      </p>
    );
  }
  return (
    <>
      <h3>Ketentuan terdekat yang sudah diperiksa</h3>
      <ul className="checked">
        {answer.checked.map((provision) => (
          <li key={place(provision)}>
            <b>{place(provision)}</b>
            <p>{provision.text}</p>
          </li>
        ))}
      </ul>
    </>
  );
}

type Props = { answer: Reviewed; stored: boolean; children?: ReactNode };

/** The answer on the left, and the law it rests on beside it. */
export function Result({ answer, stored, children }: Props) {
  const [chosen, setChosen] = useState(0);
  const desk = useRef<HTMLDivElement>(null);
  const citation = answer.citations[chosen];
  const choose = (index: number) => {
    setChosen(index);
    // On a narrow screen the source is below the answer.
    if (desk.current && desk.current.offsetLeft === 0) desk.current.scrollIntoView();
  };
  return (
    <>
      <div className="left">
        <p className="caption">
          {answer.refused
            ? `Tidak ada dasar yang cukup pada ${longDate(answer.date)}`
            : `Menurut aturan pada ${longDate(answer.date)}`}
          {stored && STORED}
        </p>
        {answer.warning && <p className="warning">{answer.warning}</p>}
        <h2 className={answer.text.length > 150 ? "answer long" : "answer"}>{answer.text}</h2>
        {answer.refused ? (
          <p className="aside">
            PasalKerja hanya menjawab kalau bunyi aturannya ada di koleksi. Isinya undang-undang dan
            peraturan pemerintah, belum peraturan menteri.
          </p>
        ) : (
          <ul className="citations" aria-label="Dasar hukum">
            {answer.citations.map((entry, i) => (
              <li key={entry.id + entry.quote}>
                <button type="button" aria-pressed={i === chosen} onClick={() => choose(i)}>
                  <span>{place(entry)}</span>
                  <span>hlm. {entry.scans[0]?.page ?? entry.page}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
        {citation?.notes.map((note) => (
          <p className="aside" key={note}>
            {note}
          </p>
        ))}
        {children}
      </div>
      <div className="desk" ref={desk}>
        {citation ? (
          <Source key={citation.id + citation.quote} citation={citation} />
        ) : (
          <Checked answer={answer} />
        )}
      </div>
    </>
  );
}

/** One of two answers that stand side by side. */
export function Half({ answer, stored = false }: { answer: Reviewed; stored?: boolean }) {
  return (
    <article className="half">
      <header>
        <h2 className="day">{longDate(answer.date)}</h2>
        <p className="caption">
          {answer.refused
            ? "Tidak ada dasar yang cukup"
            : [...new Set(answer.citations.map(place))].join(", ")}
          {stored && STORED}
        </p>
      </header>
      {answer.warning && <p className="warning">{answer.warning}</p>}
      <h3 className={answer.text.length > 150 ? "answer long" : "answer"}>{answer.text}</h3>
      <div>
        {answer.citations.map((citation) => (
          <div className="cited" key={citation.id + citation.quote}>
            <Source citation={citation} />
            {citation.notes.map((note) => (
              <p className="aside" key={note}>
                {note}
              </p>
            ))}
          </div>
        ))}
        {!answer.citations.length && <Checked answer={answer} />}
      </div>
    </article>
  );
}
