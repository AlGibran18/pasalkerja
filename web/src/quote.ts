const words = (text: string) =>
  [...text.toLowerCase().matchAll(/[\p{L}\p{N}_]+/gu)].map((match) => ({
    text: match[0],
    start: match.index,
    end: match.index + match[0].length,
  }));

/** Split a text around the quote. The two are compared by their words, as the API does. */
export function splitAtQuote(text: string, quote: string): [string, string, string] | null {
  const source = words(text);
  const wanted = words(quote);
  if (!wanted.length) return null;
  for (let i = 0; i + wanted.length <= source.length; i++) {
    if (wanted.every((word, j) => source[i + j]?.text === word.text)) {
      const start = source[i]?.start ?? 0;
      const end = source[i + wanted.length - 1]?.end ?? 0;
      return [text.slice(0, start), text.slice(start, end), text.slice(end)];
    }
  }
  return null;
}
