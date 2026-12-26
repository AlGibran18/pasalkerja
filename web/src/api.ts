/** The shapes that the API sends. `tests/test_web.py` checks the stored examples against them. */

export type Box = [left: number, top: number, right: number, bottom: number];
export type Scan = { page: number; image: string; boxes: Box[] };
export type Provision = {
  regulation: string;
  article: string;
  paragraph: number | null;
  text: string;
};
export type Citation = Provision & {
  id: string;
  page: number;
  quote: string;
  notes: string[];
  url: string;
  whole_article: { number: number | null; text: string }[];
  scans: Scan[];
};
export type Answer = {
  date: string;
  refused: boolean;
  text: string;
  citations: Citation[];
  checked: Provision[];
};
/** A mistake that was found by reading a stored answer. */
export type Reviewed = Answer & { warning?: string };
export type Reply = { note: string; answers: Reviewed[] };

/** A failure with a message for the visitor. */
export class AskError extends Error {}

function wait(seconds: number): string {
  if (seconds < 90) return `${seconds} detik`;
  if (seconds < 90 * 60) return `${Math.ceil(seconds / 60)} menit`;
  return `${Math.ceil(seconds / 3600)} jam`;
}

export async function ask(
  question: string,
  date: string,
  ongoing: boolean,
  signal: AbortSignal,
): Promise<Reply> {
  let response: Response;
  try {
    response = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, date, ongoing }),
      signal,
    });
  } catch (error) {
    if (signal.aborted) throw error;
    throw new AskError("Server tidak bisa dihubungi. Periksa sambungan internetmu.");
  }
  if (response.ok) return response.json();
  if (response.status === 429) {
    const seconds = Number(response.headers.get("Retry-After")) || 60;
    throw new AskError(`Jatah pertanyaan sedang habis. Coba lagi dalam ${wait(seconds)}.`);
  }
  if (response.status === 503) {
    const { detail } = await response.json().catch(() => ({ detail: "" }));
    throw new AskError(detail || "Layanan sedang tidak bisa menjawab. Coba lagi sebentar lagi.");
  }
  if (response.status === 422) {
    throw new AskError("Pertanyaan atau tanggalnya tidak bisa dibaca. Periksa lagi isinya.");
  }
  throw new AskError("Terjadi kesalahan di server. Coba lagi sebentar lagi.");
}
