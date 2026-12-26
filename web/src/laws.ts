import sources from "../../data/raw/sources.json";
import type { Provision } from "./api";
import { DAY, toTime } from "./dates";

type Period = { name: string; from: number; to: number; conditional: boolean };

const NEWEST = sources.reduce((a, b) => (a.effective_from > b.effective_from ? a : b));
export const NEW_LAW = { name: NEWEST.regulation, from: NEWEST.effective_from };

const periods = (law: (typeof sources)[number]): Period[] => {
  const from = toTime(law.effective_from);
  const to = law.effective_to ? toTime(law.effective_to) + DAY : Number.POSITIVE_INFINITY;
  if (law.status !== "conditional") return [{ name: law.regulation, from, to, conditional: false }];
  const change = toTime(NEW_LAW.from);
  return [
    { name: law.regulation, from, to: change, conditional: false },
    { name: `${law.regulation}, bersyarat`, from: change, to, conditional: true },
  ];
};

/** One row per law. The versions of the Job Creation Law followed each other and share a row. */
export const ROWS: Period[][] = [
  ...sources.filter((law) => !law.amending_article).map(periods),
  sources.filter((law) => law.amending_article).flatMap(periods),
]
  .map((row) => row.sort((a, b) => a.from - b.from))
  .sort((a, b) => (a[0]?.from ?? 0) - (b[0]?.from ?? 0));

export const place = ({ regulation, article, paragraph }: Omit<Provision, "text">): string =>
  `${regulation} Pasal ${article}${paragraph === null ? "" : ` ayat (${paragraph})`}`;
