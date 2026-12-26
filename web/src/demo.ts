import type { Answer, Reviewed } from "./api";
import { isDay, today } from "./dates";
import stored from "./demo.json";
import type { Asked, State } from "./useAnswer";

type Entry = {
  label: string;
  question: string;
  answers: { start: string; end: string | null; warning: string; answer: Answer }[];
};

/** The public demo has no server. It shows stored answers, for any date in the same period. */
export const DEMO = import.meta.env.MODE === "demo";
export const ENTRIES: Entry[] = DEMO ? (stored.entries as unknown as Entry[]) : [];
const NOTE = DEMO ? stored.note : "";

function answerOn(entry: Entry, date: string): Reviewed | undefined {
  const found = entry.answers.find(
    ({ start, end }) => start <= date && date <= (end ?? "9999-12-31"),
  );
  return found && { ...found.answer, date, warning: found.warning };
}

export function storedState(asked: Asked): State {
  const entry = ENTRIES.find(({ question }) => question === asked.question);
  if (!entry) return { status: "empty" };
  if (!isDay(asked.date)) return { status: "missing", message: "Isi tanggalnya dulu." };
  const first = answerOn(entry, asked.date);
  if (!first) {
    const message = "Demo ini tidak menyimpan jawaban untuk tanggal itu. Coba tanggal lain.";
    return { status: "missing", message };
  }
  const second = asked.ongoing ? answerOn(entry, today()) : undefined;
  const reply = second ? { note: NOTE, answers: [first, second] } : { note: "", answers: [first] };
  return { status: "done", asked, reply, stored: true };
}
