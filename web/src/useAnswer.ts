import { useCallback, useEffect, useRef, useState } from "react";
import { AskError, ask, type Reply } from "./api";

export type Asked = { question: string; date: string; ongoing: boolean };
export type State =
  | { status: "empty" }
  | { status: "missing"; message: string }
  | { status: "loading"; asked: Asked }
  | { status: "failed"; asked: Asked; message: string }
  | { status: "done"; asked: Asked; reply: Reply; stored: boolean };

/** One question to the API. A new question replaces the one that is still running. */
export function useAnswer(initial: State = { status: "empty" }) {
  const [state, setState] = useState(initial);
  const running = useRef<AbortController>(null);

  const show = useCallback((next: State) => {
    running.current?.abort();
    setState(next);
  }, []);

  const send = useCallback(
    async (asked: Asked) => {
      show({ status: "loading", asked });
      const controller = new AbortController();
      running.current = controller;
      let next: State;
      try {
        const reply = await ask(asked.question, asked.date, asked.ongoing, controller.signal);
        next = { status: "done", asked, reply, stored: false };
      } catch (error) {
        const message = error instanceof AskError ? error.message : "Jawabannya tidak bisa dibaca.";
        next = { status: "failed", asked, message };
      }
      if (!controller.signal.aborted) setState(next);
    },
    [show],
  );

  useEffect(() => () => running.current?.abort(), []);
  return { state, send, show };
}
