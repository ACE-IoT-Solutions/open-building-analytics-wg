import { scalar } from "../playground/csv";
/** Replace only the edited value; preserve every other raw JSON numeric token. */
export function editParameter(
  text: string,
  name: string,
  numericText: string,
): string {
  if (!Number.isFinite(scalar(numericText)))
    throw new Error("Parameter controls require a finite ASCII number.");
  const parsed: unknown = JSON.parse(text);
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed))
    throw new Error("Parameter overrides must be one JSON object.");
  const stringEnd = (start: number) => {
    for (let index = start + 1; index < text.length; index++) {
      if (text[index] === "\\") index++;
      else if (text[index] === '"') return index + 1;
    }
    throw new Error("Invalid JSON string.");
  };
  let cursor = text.indexOf("{") + 1,
    found: [number, number] | undefined;
  while (cursor < text.length) {
    while (/\s/.test(text[cursor] || "") || text[cursor] === ",") cursor++;
    if (text[cursor] === "}") break;
    const keyEnd = stringEnd(cursor),
      key = JSON.parse(text.slice(cursor, keyEnd));
    cursor = keyEnd;
    while (/\s/.test(text[cursor] || "")) cursor++;
    cursor++;
    while (/\s/.test(text[cursor] || "")) cursor++;
    const start = cursor;
    let depth = 0;
    while (cursor < text.length) {
      const char = text[cursor];
      if (char === '"') {
        cursor = stringEnd(cursor);
        continue;
      }
      if (char === "{" || char === "[") depth++;
      if ((char === "}" || char === "]") && depth) depth--;
      else if ((char === "," || char === "}") && !depth) break;
      cursor++;
    }
    let end = cursor;
    while (/\s/.test(text[end - 1] || "")) end--;
    if (key === name) found = [start, end];
  }
  let token = numericText.trim();
  try {
    JSON.parse(token);
  } catch {
    const number = scalar(token);
    token = Object.is(number, -0) ? "-0.0" : JSON.stringify(number);
  }
  if (found) return text.slice(0, found[0]) + token + text.slice(found[1]);
  const end = text.lastIndexOf("}");
  return (
    text.slice(0, end) +
    (Object.keys(parsed).length ? "," : "") +
    JSON.stringify(name) +
    ":" +
    token +
    text.slice(end)
  );
}
