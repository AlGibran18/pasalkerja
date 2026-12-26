import type { Draft } from "./App";
import { isDay, longDate } from "./dates";
import { DEMO, storedState } from "./demo";
import { EXAMPLES, storedAnswer } from "./examples";
import { DateField, QuestionForm, QuestionPicker } from "./Fields";
import { Failed, Half, Missing, Waiting } from "./Result";
import type { Asked, State, useAnswer } from "./useAnswer";

type Side = ReturnType<typeof useAnswer>;
type Props = { draft: Draft; onDraft: (change: Partial<Draft>) => void; sides: [Side, Side] };

export function ComparePage({ draft, onDraft, sides }: Props) {
  const question = draft.question.trim();
  const [first, second] = draft.pair;
  const asked = [first, second].map((date) => ({ question, date, ongoing: false }));
  const states = asked
    .map((entry, i) => (DEMO ? storedState(entry) : sides[i]?.state))
    .filter((state) => state !== undefined);
  const changed = states.some(
    (state, i) =>
      state.status === "done" && JSON.stringify(state.asked) !== JSON.stringify(asked[i]),
  );

  const pair = (
    <div className="pair">
      <DateField
        label="Tanggal pertama"
        value={first}
        onChange={(date) => onDraft({ pair: [date, second] })}
      />
      <DateField
        label="Tanggal kedua"
        value={second}
        onChange={(date) => onDraft({ pair: [first, date] })}
      />
    </div>
  );

  return (
    <main>
      <h1 className="hidden">Bandingkan jawaban pada dua tanggal</h1>
      {DEMO ? (
        <QuestionPicker
          question={draft.question}
          onQuestion={(value) => onDraft({ question: value })}
        >
          {pair}
        </QuestionPicker>
      ) : (
        <QuestionForm
          question={draft.question}
          onQuestion={(value) => onDraft({ question: value })}
          dates={draft.pair}
          action="Bandingkan jawaban"
          onSubmit={() => {
            for (const [i, side] of sides.entries()) {
              const entry = asked[i];
              if (entry) side.send(entry);
            }
          }}
          examples={EXAMPLES.filter((example) => example.answers.length > 1)}
          onExample={(example) => {
            const [a, b] = example.answers;
            if (!a || !b) return;
            onDraft({ question: example.question, pair: [a.date, b.date] });
            sides[0].show(storedAnswer(example.question, a));
            sides[1].show(storedAnswer(example.question, b));
          }}
        >
          {pair}
        </QuestionForm>
      )}
      {changed && (
        <p className="changed" role="status">
          Pertanyaan atau tanggalnya sudah berubah. Tekan Bandingkan jawaban untuk memperbarui.
        </p>
      )}
      <section className={`result${changed ? " old" : ""}`} aria-label="Dua jawaban">
        {states.map((state, i) => (
          <OneSide
            // biome-ignore lint/suspicious/noArrayIndexKey: the two sides never change places
            key={i}
            state={state}
            day={draft.pair[i] ?? ""}
            onRetry={(entry) => sides[i]?.send(entry)}
          />
        ))}
      </section>
    </main>
  );
}

function OneSide(props: { state: State; day: string; onRetry: (asked: Asked) => void }) {
  const { state } = props;
  if (state.status === "done") {
    return state.reply.answers.map((answer) => (
      <Half
        key={`${state.asked.question} ${answer.date} ${answer.text}`}
        answer={answer}
        stored={state.stored}
      />
    ));
  }
  return (
    <article className="half">
      <header>
        <h2 className="day">
          {"asked" in state
            ? longDate(state.asked.date)
            : isDay(props.day)
              ? longDate(props.day)
              : "Belum ada tanggal"}
        </h2>
      </header>
      {state.status === "missing" && <Missing message={state.message} />}
      {state.status === "loading" && <Waiting />}
      {state.status === "failed" && (
        <Failed message={state.message} onRetry={() => props.onRetry(state.asked)} />
      )}
      {state.status === "empty" && (
        <p className="aside">Tekan Bandingkan jawaban untuk mencari jawaban pada tanggal ini.</p>
      )}
    </article>
  );
}
