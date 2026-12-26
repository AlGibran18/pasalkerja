import { useEffect, useRef, useState } from "react";
import type { Citation } from "./api";
import { place } from "./laws";
import { address } from "./paths";
import { splitAtQuote } from "./quote";

/** The cited article: the page of the official PDF with the quote marked, or its text. */
export function Source({ citation }: { citation: Citation }) {
  const marked = citation.scans.some((scan) => scan.boxes.length > 0);
  const [mode, setMode] = useState<"page" | "text">(marked ? "page" : "text");
  const [broken, setBroken] = useState(false);
  const shown = broken || !citation.scans.length ? "text" : mode;
  const pages = citation.scans.map((scan) => scan.page);
  const first = pages[0] ?? citation.page;

  return (
    <div className="source">
      <div className="tools">
        <strong>
          {citation.regulation}, halaman {pages.length > 1 ? pages.join(" dan ") : first}
        </strong>
        {citation.scans.length > 0 && !broken && (
          <>
            <button type="button" aria-pressed={shown === "page"} onClick={() => setMode("page")}>
              Naskah asli
            </button>
            <button type="button" aria-pressed={shown === "text"} onClick={() => setMode("text")}>
              Teks pasal
            </button>
          </>
        )}
        <a href={`${citation.url}#page=${first}`} target="_blank" rel="noreferrer">
          Buka PDF
        </a>
      </div>
      {shown === "page" && !marked && (
        <p className="hint">
          Letak kutipannya tidak terbaca pasti di pindaian ini. Lihat teks pasal.
        </p>
      )}
      {shown === "page" ? (
        <Pages citation={citation} onError={() => setBroken(true)} />
      ) : (
        <ArticleText citation={citation} />
      )}
    </div>
  );
}

/* Both views below scroll, so they can be reached by keyboard. */

function Pages({ citation, onError }: { citation: Citation; onError: () => void }) {
  const view = useRef<HTMLElement>(null);
  const [loaded, setLoaded] = useState(0);
  const ready = loaded >= citation.scans.length;

  useEffect(() => {
    const element = view.current;
    if (!ready || !element) return;
    const showQuote = () => {
      const mark = element.querySelector<HTMLElement>(".mark");
      if (!mark) return;
      const offset = mark.getBoundingClientRect().top - element.getBoundingClientRect().top;
      element.scrollTop += offset - element.clientHeight * 0.33;
    };
    showQuote();
    // A new width gives a new height, and the quote would slide out of view.
    let width = element.clientWidth;
    const observer = new ResizeObserver(() => {
      if (element.clientWidth === width) return;
      width = element.clientWidth;
      showQuote();
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, [ready]);

  return (
    <section
      className="view"
      ref={view}
      tabIndex={0}
      role="group"
      aria-label={`Halaman PDF ${place(citation)}`}
    >
      {citation.scans.map((scan) => (
        <div className="sheet" key={scan.page}>
          <img
            src={address(scan.image)}
            width={1270}
            height={1960}
            alt={`Halaman ${scan.page} ${citation.regulation}. Kutipan: ${citation.quote}`}
            onLoad={() => setLoaded((count) => count + 1)}
            onError={onError}
          />
          {ready &&
            scan.boxes.map(([left, top, right, bottom], i) => {
              // Strokes meet between two lines, and never lie over each other.
              const before = scan.boxes[i - 1];
              const after = scan.boxes[i + 1];
              const start = Math.max(top - 0.3, before ? (before[3] + top) / 2 : 0);
              const end = Math.min(bottom + 0.3, after ? (bottom + after[1]) / 2 : 100);
              return (
                <span
                  key={top}
                  className="mark"
                  style={{
                    left: `${left - 0.4}%`,
                    top: `${start}%`,
                    width: `${right - left + 0.8}%`,
                    height: `${end - start}%`,
                    animationDelay: `${0.1 + i * 0.22}s`,
                  }}
                />
              );
            })}
        </div>
      ))}
    </section>
  );
}

function ArticleText({ citation }: { citation: Citation }) {
  const parts = splitAtQuote(citation.text, citation.quote);
  return (
    <section className="view text" tabIndex={0} role="group" aria-label={`Teks ${place(citation)}`}>
      <h3>Pasal {citation.article}</h3>
      {citation.whole_article.map(({ number, text }) => (
        <div className={number === null ? "paragraph alone" : "paragraph"} key={number}>
          {number !== null && <span>({number})</span>}
          <p>
            {number === citation.paragraph && parts ? (
              <>
                {parts[0]}
                <mark>{parts[1]}</mark>
                {parts[2]}
              </>
            ) : (
              text
            )}
          </p>
        </div>
      ))}
      {!parts && (
        <p className="elsewhere">
          Kutipan dari penjelasan atau catatan pasal ini: <mark>{citation.quote}</mark>
        </p>
      )}
    </section>
  );
}
