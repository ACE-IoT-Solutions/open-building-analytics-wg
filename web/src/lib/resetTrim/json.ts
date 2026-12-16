/** Lexical JSON member editing only; never decode or transform caller history. */
function stringEnd(text: string, start: number) {
  let next = start;
  while ((next = text.indexOf('"', next + 1)) >= 0) {
    let slash = next - 1;
    while (text[slash] === "\\") slash--;
    if ((next - slash - 1) % 2 === 0) return next + 1;
  }
  throw new Error("Unclosed JSON string.");
}
export function members(text: string) {
  let i = 0;
  const space = () => {
    while (/\s/.test(text[i] || "")) i++;
  };
  space();
  if (text[i++] !== "{") throw new Error("One JSON object is required.");
  const result = new Map<string, [number, number]>();
  while (i < text.length) {
    space();
    if (text[i] === "}") return result;
    if (text[i] !== '"') throw new Error("JSON object key required.");
    const end = stringEnd(text, i),
      key: string = JSON.parse(text.slice(i, end));
    if (result.has(key))
      throw new Error("Edit duplicate keys in the raw request first.");
    i = end;
    space();
    if (text[i++] !== ":") throw new Error("JSON colon required.");
    space();
    const start = i,
      punctuation = /["{}\[\],]/g;
    punctuation.lastIndex = i;
    let depth = 0,
      match: RegExpExecArray | null;
    // Built-in string search skips ordinary text; JS visits structural tokens only.
    while ((match = punctuation.exec(text))) {
      const ch = match[0];
      if (ch === '"') {
        punctuation.lastIndex = stringEnd(text, match.index);
        continue;
      }
      if (ch === "{" || ch === "[") depth++;
      else if ((ch === "}" || ch === "]") && depth) depth--;
      else if ((ch === "," || ch === "}") && !depth) {
        i = match.index;
        break;
      }
    }
    if (!match) throw new Error("Unclosed JSON object.");
    let stop = i;
    while (/\s/.test(text[stop - 1] || "")) stop--;
    result.set(key, [start, stop]);
    if (text[i] === ",") i++;
    else if (text[i] !== "}") throw new Error("Unclosed JSON object.");
  }
  throw new Error("Unclosed JSON object.");
}
export function member(text: string, key: string) {
  const span = members(text).get(key);
  if (!span) throw new Error(`Missing request member ${key}.`);
  return text.slice(...span);
}
export function replace(
  text: string,
  key: string,
  value: string,
  spans = members(text),
) {
  JSON.parse(value); // Independently frame only the replacement; discard the copy.
  const span = spans.get(key);
  if (!span) throw new Error(`Missing request member ${key}.`);
  return text.slice(0, span[0]) + value + text.slice(span[1]);
}
