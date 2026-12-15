/** CSV ingress and lexical JSON framing only; all screening belongs to native WASM. */
import { parseCsv, scalar } from "../playground/csv";
export function fragment(text: string): string {
  JSON.parse(text); // Discard parsed copy: preserve signed zero and parameter literal text.
  return text;
}
export function configJson(
  binding: string,
  params: string,
  weather: boolean,
): string {
  for (const [text, code, path] of [
    [params, "invalid_parameter", "/params"],
    [binding, "invalid_binding", "/economizerBinding"],
  ]) {
    try {
      fragment(text);
    } catch {
      throw {
        code,
        path,
        message: "Provide one independently framed JSON value.",
      };
    }
  }
  return `{"params":${params},"economizerBinding":${binding}${weather ? ',"weather":{}' : ""}}`;
}
export function csvFrame(
  bytes: ArrayBuffer,
  clock: string,
  identity = "",
  allowEmpty = false,
): string {
  if (clock === identity)
    throw new Error("Clock and equipment identity columns must differ.");
  const { headers, rows } = parseCsv(bytes, allowEmpty);
  const clockIndex = headers.indexOf(clock),
    identityIndex = headers.indexOf(identity);
  if (clockIndex < 0)
    throw new Error("Declare an existing UTC calendar clock column.");
  if (identity && identityIndex < 0)
    throw new Error("Declared identity column is absent.");
  const timestamps = rows.map((row) => JSON.stringify(row[clockIndex]));
  const columns = headers.flatMap((name, index) => {
    if (index === clockIndex || index === identityIndex) return [];
    const values = rows.map((row) => {
      const number = scalar(row[index]);
      return Number.isFinite(number)
        ? Object.is(number, -0)
          ? "-0.0"
          : JSON.stringify(number)
        : "null";
    });
    return [`${JSON.stringify(name)}:[${values.join(",")}]`];
  });
  const ids = identity
    ? `,"equipment_ids":${JSON.stringify(rows.map((row) => row[identityIndex]))}`
    : "";
  return `{"timestamps":[${timestamps.join(",")}],"columns":{${columns.join(",")}}${ids}}`;
}
export function requestJson(
  frame: string,
  binding: string,
  params: string,
  weather?: string,
): string {
  return `{"frame":${fragment(frame)},"params":${fragment(params)},"economizerBinding":${fragment(binding)}${weather === undefined ? "" : `,"weather":${fragment(weather)}`}}`;
}
