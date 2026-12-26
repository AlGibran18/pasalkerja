export const DAY = 24 * 60 * 60 * 1000;

/** Dates are plain "YYYY-MM-DD" text. As numbers they are midnight UTC, in every time zone. */
export const toTime = (day: string): number => Date.parse(`${day}T00:00:00Z`);
export const toDay = (time: number): string => new Date(time).toISOString().slice(0, 10);

export const isDay = (text: string): boolean =>
  /^\d{4}-\d{2}-\d{2}$/.test(text) &&
  !Number.isNaN(toTime(text)) &&
  toDay(toTime(text)) === text &&
  text >= "0001-01-01";

/** Today in Western Indonesia, as the API counts it. */
export const today = (): string =>
  new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Jakarta" }).format(new Date());

const LONG = new Intl.DateTimeFormat("id-ID", {
  day: "numeric",
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});
export const longDate = (day: string): string => LONG.format(toTime(day));
