import type { CSSProperties } from "react";
import { DAY, isDay, longDate, toDay, today, toTime } from "./dates";
import { ROWS } from "./laws";

const START = toTime("2019-01-01"); // Before this only one of the laws was in force.
const END = toTime(today()) + 200 * DAY;
const place = (time: number) =>
  (100 * (Math.min(END, Math.max(START, time)) - START)) / (END - START);
const YEARS = Array.from({ length: 40 }, (_, i) => 2019 + i).filter(
  (year) => toTime(`${year}-01-01`) < END - 45 * DAY,
);

/** The laws in force, with a line on the chosen day. Dragging the line changes the day. */
export function Timeline({ day, onChange }: { day: string; onChange: (day: string) => void }) {
  const time = isDay(day) ? toTime(day) : null;
  return (
    <div className="plot">
      {ROWS.map((row) => (
        <div className="lane" key={row[0]?.name}>
          {row.map(({ name, from, to, conditional }) => {
            const active = time !== null && from <= time && time < to;
            const width = place(to) - place(from);
            const label = conditional
              ? ""
              : from < START
                ? `${name}, sejak ${toDay(from).slice(0, 4)}`
                : name;
            return (
              <div
                key={name}
                className={`bar${active ? " active" : ""}${conditional ? " conditional" : ""}`}
                style={{ left: `${place(from)}%`, width: `calc(${width}% - 2px)` }}
                title={name}
              >
                {width >= 14 && <span>{label}</span>}
              </div>
            );
          })}
          {row.map(
            ({ name, from, to, conditional }) =>
              // The newest law is still a short bar. Its name stands before it, clear of the pin.
              to > END &&
              !conditional &&
              place(to) - place(from) < 14 && (
                <span
                  key={name}
                  className="outside"
                  style={
                    {
                      "--bar": `${100 - place(from)}%`,
                      "--pin": `${100 - (time !== null && time < from && place(time) > 45 ? place(time) : place(from))}%`,
                    } as CSSProperties
                  }
                >
                  {name}
                </span>
              ),
          )}
        </div>
      ))}
      <div className="years" aria-hidden="true">
        {YEARS.map((year) => (
          <span key={year} style={{ left: `${place(toTime(`${year}-01-01`))}%` }}>
            <i>{String(year).slice(0, 2)}</i>
            {String(year).slice(2)}
          </span>
        ))}
      </div>
      {time !== null && (
        <>
          <input
            type="range"
            aria-label="Geser tanggal kejadian"
            aria-valuetext={longDate(day)}
            min={START / DAY}
            max={END / DAY}
            value={Math.min(END, Math.max(START, time)) / DAY}
            onChange={(event) => onChange(toDay(Number(event.target.value) * DAY))}
          />
          <div className="pin" style={{ left: `${place(time)}%` }} />
        </>
      )}
    </div>
  );
}
