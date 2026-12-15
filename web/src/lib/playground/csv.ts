/** UTF-8 CSV and typed numeric ingress only. This module contains no rule logic. */
export function parseCsv(
  bytes: ArrayBuffer,
  allowEmpty = false,
): {
  headers: string[];
  rows: string[][];
} {
  if (bytes.byteLength > 64 * 1024 * 1024)
    throw new Error("CSV exceeds the 64 MiB local limit.");
  const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  const records: string[][] = [];
  let row: string[] = [],
    field = "",
    quoted = false,
    closed = false;
  const finishField = () => {
    row.push(field);
    if (row.length > 256) throw new Error("CSV exceeds 256 columns.");
    field = "";
    closed = false;
  };
  const finishRow = () => {
    finishField();
    records.push(row);
    if (records.length > 250_001) throw new Error("CSV exceeds 250,000 rows.");
    row = [];
  };
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"') {
        if (text[i + 1] === '"') {
          field += '"';
          i++;
        } else {
          quoted = false;
          closed = true;
        }
      } else field += c;
    } else if (c === '"') {
      if (field || closed) throw new Error("Unexpected quote in CSV field.");
      quoted = true;
    } else if (c === ",") finishField();
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      finishRow();
    } else {
      if (closed) throw new Error("Characters after closing CSV quote.");
      field += c;
    }
  }
  if (quoted) throw new Error("Unclosed CSV quote.");
  if (field || row.length || closed) finishRow();
  const headers = records.shift() || [];
  if (!headers.length || headers.some((h) => !h.trim()))
    throw new Error("CSV headers must be nonempty.");
  if (new Set(headers).size !== headers.length)
    throw new Error("Duplicate CSV headers.");
  if (!records.length && !allowEmpty)
    throw new Error("CSV has no observations.");
  if (records.length > 250_000) throw new Error("CSV exceeds 250,000 rows.");
  if (records.some((r) => r.length !== headers.length))
    throw new Error("CSV row width differs from its header.");
  return { headers, rows: records };
}
const decimal = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;
export function scalar(text: string): number {
  const value = text.trim();
  if (!decimal.test(value)) return NaN;
  const result = Number(value);
  return Number.isFinite(result) ? result : NaN;
}
export function clock(text: string, format: "iso" | "unix"): number {
  if (format === "unix") {
    const value = scalar(text);
    if (!Number.isFinite(value)) throw new Error("Invalid Unix timestamp.");
    return value;
  }
  const match =
    /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d+)?(Z|[+-]\d{2}:\d{2})$/.exec(
      text,
    );
  if (!match)
    throw new Error(
      "Timestamp requires ISO 8601 with explicit Z or numeric UTC offset; offset-free clocks are ambiguous.",
    );
  const [, year, month, day, hour, minute, second, fraction = "", offset] =
    match;
  const base = Date.parse(
    `${year}-${month}-${day}T${hour}:${minute}:${second}Z`,
  );
  const check = new Date(base);
  if (
    !Number.isFinite(base) ||
    check.getUTCFullYear() !== +year ||
    check.getUTCMonth() + 1 !== +month ||
    check.getUTCDate() !== +day ||
    +hour > 23 ||
    +minute > 59 ||
    +second > 59
  )
    throw new Error("Invalid calendar timestamp.");
  let shift = 0;
  if (offset !== "Z") {
    const hours = Number(offset.slice(1, 3)),
      minutes = Number(offset.slice(4));
    if (hours > 23 || minutes > 59) throw new Error("Invalid UTC offset.");
    shift = (hours * 3600 + minutes * 60) * (offset[0] === "+" ? 1 : -1);
  }
  // Normalize the integral UTC clock before rounding its fractional component to f64.
  return base / 1000 - shift + Number(`0${fraction || ".0"}`);
}
export function cell(value: unknown): string {
  const text = String(value ?? "");
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}
