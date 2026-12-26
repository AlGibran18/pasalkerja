import { type FormEvent, type ReactNode, useId, useState } from "react";
import { isDay, longDate } from "./dates";
import { ENTRIES } from "./demo";
import type { EXAMPLES } from "./examples";

export const isQuestion = (text: string) => /[\p{L}\p{N}]/u.test(text);

type Props = {
  question: string;
  onQuestion: (question: string) => void;
  dates: string[];
  action: string;
  onSubmit: () => void;
  examples: typeof EXAMPLES;
  onExample: (example: (typeof EXAMPLES)[number]) => void;
  children: ReactNode;
};

export function QuestionForm(props: Props) {
  const id = useId();
  const [problem, setProblem] = useState("");

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const ready = isQuestion(props.question);
    if (!ready) setProblem("Tulis pertanyaannya dulu.");
    else if (!props.dates.every(isDay)) setProblem("Isi tanggalnya dulu.");
    else {
      setProblem("");
      props.onSubmit();
      return;
    }
    const field = ready ? 'input[type="date"]' : "textarea";
    event.currentTarget.querySelector<HTMLElement>(field)?.focus();
  };

  return (
    <form className="band" onSubmit={submit} noValidate>
      <div className="ask">
        <div>
          <label htmlFor={id}>Pertanyaan</label>
          <textarea
            id={id}
            rows={1}
            maxLength={1000}
            value={props.question}
            placeholder="Tulis pertanyaan tentang pekerjaanmu"
            aria-describedby={`${id}-problem`}
            onChange={(event) => props.onQuestion(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                event.preventDefault();
                event.currentTarget.form?.requestSubmit();
              }
            }}
          />
        </div>
        <button type="submit" className="main">
          {props.action}
        </button>
      </div>
      <p className="problem" id={`${id}-problem`} role="alert">
        {problem}
      </p>
      <div className="examples">
        <span id={`${id}-examples`}>Contoh:</span>
        <ul aria-labelledby={`${id}-examples`}>
          {props.examples.map((example) => (
            <li key={example.label}>
              <button
                type="button"
                aria-pressed={example.question === props.question}
                onClick={() => {
                  setProblem("");
                  props.onExample(example);
                }}
              >
                {example.label}
              </button>
            </li>
          ))}
        </ul>
      </div>
      {props.children}
    </form>
  );
}

export function DateField(props: {
  label: string;
  value: string;
  onChange: (day: string) => void;
}) {
  const id = useId();
  return (
    <div className="date">
      <label htmlFor={id}>{props.label}</label>
      <input
        id={id}
        type="date"
        min="0001-01-01"
        max="9999-12-31"
        value={props.value}
        aria-describedby={`${id}-long`}
        onChange={(event) => props.onChange(event.target.value)}
      />
      {/* Browsers write 03/10 as 3 October or as 10 March, depending on their language. */}
      <p id={`${id}-long`}>{isDay(props.value) ? longDate(props.value) : "Belum diisi"}</p>
    </div>
  );
}

const SHORTCUTS = 5;
const RUN_IT = "https://github.com/AlGibran18/pasalkerja#quick-start";

/** In the demo a question is chosen, not typed. Its answer follows at once. */
export function QuestionPicker(props: {
  question: string;
  onQuestion: (question: string) => void;
  children: ReactNode;
}) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const choose = (question: string) => {
    setOpen(false);
    props.onQuestion(question);
  };
  return (
    <div className="band">
      <div className="ask">
        <div>
          <p className="label">Pertanyaan</p>
          <p className="chosen" aria-live="polite">
            {props.question}
          </p>
        </div>
        <button
          type="button"
          className="main"
          aria-expanded={open}
          aria-controls={id}
          onClick={() => setOpen(!open)}
        >
          {open ? "Tutup daftar" : "Ganti pertanyaan"}
        </button>
      </div>
      <ul className="choices" id={id} hidden={!open}>
        {ENTRIES.map(({ question }) => (
          <li key={question}>
            <button
              type="button"
              aria-pressed={question === props.question}
              onClick={() => choose(question)}
            >
              {question}
            </button>
          </li>
        ))}
      </ul>
      <div className="examples">
        <span id={`${id}-examples`}>Contoh:</span>
        <ul aria-labelledby={`${id}-examples`}>
          {ENTRIES.slice(0, SHORTCUTS).map(({ label, question }) => (
            <li key={label}>
              <button
                type="button"
                aria-pressed={question === props.question}
                onClick={() => choose(question)}
              >
                {label}
              </button>
            </li>
          ))}
        </ul>
      </div>
      <p className="demo">
        Demo ini berisi {ENTRIES.length} pertanyaan dengan jawaban yang sudah disimpan. Untuk
        bertanya bebas, <a href={RUN_IT}>jalankan programnya sendiri</a>.
      </p>
      {props.children}
    </div>
  );
}
