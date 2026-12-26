import type { Answer } from "./api";
import stored from "./examples.json";
import type { State } from "./useAnswer";

type Example = { label: string; question: string; answers: Answer[] };

/** Answers that the program gave earlier, so the first page shows something real at once. */
export const EXAMPLES = stored as unknown as Example[];

export const storedAnswer = (question: string, answer: Answer): State => ({
  status: "done",
  asked: { question, date: answer.date, ongoing: false },
  reply: { note: "", answers: [answer] },
  stored: true,
});
