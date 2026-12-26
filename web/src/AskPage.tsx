import { useEffect, useRef } from "react";
import type { Draft } from "./App";
import { isDay, longDate, today } from "./dates";
import { DEMO, storedState } from "./demo";
import { EXAMPLES, storedAnswer } from "./examples";
import { DateField, QuestionForm, QuestionPicker } from "./Fields";
import { NEW_LAW } from "./laws";
import { address } from "./paths";
import { Failed, Half, Missing, Result, Waiting } from "./Result";
import { Timeline } from "./Timeline";
import type { useAnswer } from "./useAnswer";

type Props = {
  draft: Draft;
  onDraft: (change: Partial<Draft>) => void;
  answer: ReturnType<typeof useAnswer>;
  onCompare: () => void;
};

export function AskPage({ draft, onDraft, answer, onCompare }: Props) {
  const { send, show } = answer;
  const result = useRef<HTMLElement>(null);
  // A contract that began under the old law and still runs has two possible answers.
  const canBeOngoing = isDay(draft.date) && draft.date < NEW_LAW.from && today() >= NEW_LAW.from;
  const now = {
    question: draft.question.trim(),
    date: draft.date,
    ongoing: canBeOngoing && draft.ongoing,
  };
  const state = DEMO ? storedState(now) : answer.state;
  const changed = state.status === "done" && JSON.stringify(now) !== JSON.stringify(state.asked);

  const status = state.status;
  useEffect(() => {
    const top = result.current?.getBoundingClientRect().top ?? 0;
    if (status === "loading" && top > window.innerHeight * 0.6) result.current?.scrollIntoView();
  }, [status]);

  const when = (
    <div className="when">
      <div>
        <DateField
          label="Tanggal kejadian"
          value={draft.date}
          onChange={(date) => onDraft({ date })}
        />
        <label className={canBeOngoing ? "check" : "check off"}>
          <input
            type="checkbox"
            checked={canBeOngoing && draft.ongoing}
            disabled={!canBeOngoing}
            onChange={(event) => onDraft({ ongoing: event.target.checked })}
          />
          Masih berjalan sampai sekarang
        </label>
      </div>
      <Timeline day={draft.date} onChange={(date) => onDraft({ date })} />
    </div>
  );

  return (
    <main>
      <h1 className="hidden">Tanya hukum ketenagakerjaan menurut tanggal kejadian</h1>
      {DEMO ? (
        <QuestionPicker question={draft.question} onQuestion={(question) => onDraft({ question })}>
          {when}
        </QuestionPicker>
      ) : (
        <QuestionForm
          question={draft.question}
          onQuestion={(question) => onDraft({ question })}
          dates={[draft.date]}
          action="Cari jawaban"
          onSubmit={() => send(now)}
          examples={EXAMPLES}
          onExample={(example) => {
            const [first] = example.answers;
            if (!first) return;
            onDraft({ question: example.question, date: first.date, ongoing: false });
            show(storedAnswer(example.question, first));
          }}
        >
          {when}
        </QuestionForm>
      )}

      {changed && (
        <p className="changed" role="status">
          Pertanyaan atau tanggalnya sudah berubah. Tekan Cari jawaban untuk memperbarui.
        </p>
      )}
      <section
        className={`result${changed ? " old" : ""}`}
        ref={result}
        aria-label="Jawaban"
        aria-busy={status === "loading"}
      >
        {state.status === "empty" && (
          <div className="left">
            <h2 className="answer">Tulis pertanyaan, lalu isi tanggal kejadiannya.</h2>
          </div>
        )}
        {state.status === "missing" && (
          <>
            <div className="left">
              <Missing message={state.message} />
            </div>
            <div className="desk" />
          </>
        )}
        {state.status === "loading" && (
          <>
            <div className="left">
              <Waiting />
            </div>
            <div className="desk" />
          </>
        )}
        {state.status === "failed" && (
          <>
            <div className="left">
              <Failed message={state.message} onRetry={() => send(state.asked)} />
            </div>
            <div className="desk" />
          </>
        )}
        {state.status === "done" &&
          (state.reply.answers.length > 1 ? (
            <>
              <p className="note">{state.reply.note}</p>
              {state.reply.answers.map((entry) => (
                <Half key={entry.date} answer={entry} />
              ))}
            </>
          ) : (
            state.reply.answers.map((entry) => (
              <Result
                key={`${state.asked.question} ${entry.date} ${entry.text}`}
                answer={entry}
                stored={state.stored}
              >
                {state.reply.note && <p className="aside">{state.reply.note}</p>}
                <p className="aside">
                  <a
                    href={address("/bandingkan")}
                    onClick={(event) => {
                      if (event.metaKey || event.ctrlKey || event.shiftKey) return;
                      event.preventDefault();
                      onCompare();
                    }}
                  >
                    Bandingkan dengan tanggal lain
                  </a>
                </p>
              </Result>
            ))
          ))}
      </section>
      <p className="hidden" role="status">
        {state.status === "done" && !state.stored
          ? `Jawaban siap untuk ${longDate(state.asked.date)}.`
          : ""}
      </p>
    </main>
  );
}
