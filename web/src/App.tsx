import { type MouseEvent, useEffect, useState } from "react";
import { AboutPage } from "./AboutPage";
import { AskPage } from "./AskPage";
import { ComparePage } from "./ComparePage";
import { today } from "./dates";
import { DEMO } from "./demo";
import { EvaluationPage } from "./EvaluationPage";
import { EXAMPLES, storedAnswer } from "./examples";
import { NEW_LAW } from "./laws";
import { address, currentPath } from "./paths";
import { useAnswer } from "./useAnswer";

export type Draft = {
  question: string;
  date: string;
  ongoing: boolean;
  pair: [string, string];
};

const PAGES = [
  { path: "/", name: "Tanya" },
  { path: "/bandingkan", name: "Bandingkan" },
  { path: "/evaluasi", name: "Evaluasi" },
  { path: "/tentang", name: "Tentang" },
];
const [EXAMPLE] = EXAMPLES;
const [OLD, NEW] = EXAMPLE?.answers ?? [];
const stored = (answer: typeof OLD) =>
  EXAMPLE && answer ? storedAnswer(EXAMPLE.question, answer) : ({ status: "empty" } as const);

export function App() {
  const [path, setPath] = useState(currentPath());
  const [draft, setDraft] = useState<Draft>({
    question: EXAMPLE?.question ?? "",
    date: OLD?.date ?? today(),
    ongoing: false,
    pair: [OLD?.date ?? NEW_LAW.from, NEW?.date ?? today()],
  });
  // The answers live here, so they stay when the visitor changes page.
  const answer = useAnswer(stored(OLD));
  const left = useAnswer(stored(OLD));
  const right = useAnswer(stored(NEW));
  const change = (part: Partial<Draft>) => setDraft((old) => ({ ...old, ...part }));

  useEffect(() => {
    const follow = () => setPath(currentPath());
    window.addEventListener("popstate", follow);
    return () => window.removeEventListener("popstate", follow);
  }, []);

  const page = PAGES.find((entry) => entry.path === path) ?? PAGES[0];
  useEffect(() => {
    document.title = `${page?.name} | PasalKerja`;
  }, [page]);

  const go = (next: string) => {
    window.history.pushState(null, "", address(next));
    setPath(next);
    window.scrollTo(0, 0);
  };
  const follow = (event: MouseEvent, next: string) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    go(next);
  };

  /** Bring the answer on the page along, and ask only for the other date. */
  const compare = () => {
    if (DEMO) {
      const { date } = draft;
      const old = date < NEW_LAW.from;
      change({ pair: old ? [date, today()] : [draft.pair[0], date] });
      go("/bandingkan");
      return;
    }
    const { state } = answer;
    if (state.status === "done" && state.reply.answers.length === 1) {
      const { question, date } = state.asked;
      const other = EXAMPLES.find((example) => example.question === question)?.answers.find(
        (entry) => entry.date !== date,
      );
      const old = date < NEW_LAW.from;
      const otherDate = other?.date ?? (old ? today() : OLD?.date) ?? today();
      const [near, far] = old ? [left, right] : [right, left];
      near.show({ ...state, asked: { ...state.asked, ongoing: false } });
      far.show(other ? storedAnswer(question, other) : { status: "empty" });
      change({ question, pair: old ? [date, otherDate] : [otherDate, date] });
    }
    go("/bandingkan");
  };

  return (
    <>
      <header className="top">
        <a href={address("/")} className="name" onClick={(event) => follow(event, "/")}>
          PasalKerja
        </a>
        <nav aria-label="Halaman">
          {PAGES.map((entry) => (
            <a
              key={entry.path}
              href={address(entry.path)}
              aria-current={entry === page ? "page" : undefined}
              onClick={(event) => follow(event, entry.path)}
            >
              {entry.name}
            </a>
          ))}
        </nav>
      </header>
      {page?.path === "/evaluasi" && <EvaluationPage />}
      {page?.path === "/tentang" && <AboutPage />}
      {page?.path === "/bandingkan" && (
        <ComparePage draft={draft} onDraft={change} sides={[left, right]} />
      )}
      {page?.path === "/" && (
        <AskPage draft={draft} onDraft={change} answer={answer} onCompare={compare} />
      )}
      <footer>
        <p>
          Alat informasi, bukan nasihat hukum.{" "}
          {DEMO
            ? "Demo ini tidak mengirim atau menyimpan apa pun yang kamu pilih."
            : "Pertanyaan dikirim ke Google dan dipakai untuk memperbaiki produknya, jadi jangan menulis nama atau data pribadi."}
        </p>
        <a href="https://github.com/AlGibran18/pasalkerja">Kode sumber</a>
      </footer>
    </>
  );
}
