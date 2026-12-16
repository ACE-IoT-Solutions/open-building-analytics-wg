/** Explicit input transport only. No VPACC statistics, readiness or assessment math. */
import { parseCsv, scalar } from "../playground/csv";
import { exactJson } from "../aircx/transport";
export function fragment(text: string): string {
  JSON.parse(text);
  return text;
}
export function requestJson(
  binding: string,
  params: string,
  frame?: string,
): string {
  return `{"params":${fragment(params)},"vpaccBinding":${fragment(binding)}${frame === undefined ? "" : `,"frame":${fragment(frame)}`}}`;
}
export function csvFrame(bytes: ArrayBuffer, bindingJson: string): string {
  const binding = JSON.parse(bindingJson),
    csv = parseCsv(bytes, true);
  const clock = csv.headers.indexOf("timestamp_utc"),
    identity = csv.headers.indexOf("equipment_id");
  const occupied = binding.roles.occupied.column,
    numeric = binding.occupancyEncoding.kind === "numeric-zero-one";
  const columns = Object.fromEntries(
    csv.headers
      .filter((_, index) => index !== clock && index !== identity)
      .map((name) => {
        const index = csv.headers.indexOf(name);
        return [
          name,
          csv.rows.map((row) => {
            const text = row[index];
            if (name === occupied && !numeric)
              return text === "true" ? true : text === "false" ? false : null;
            const number = scalar(text);
            return Number.isFinite(number) ? number : null;
          }),
        ];
      }),
  );
  return exactJson({
    columns,
    ...(clock < 0 ? {} : { timestamps: csv.rows.map((row) => row[clock]) }),
    ...(identity < 0
      ? {}
      : { equipment_ids: csv.rows.map((row) => row[identity]) }),
  });
}
export function presetCsv(
  rows: Record<string, string>[],
  canonicalColumns: string[],
): string {
  const headers = rows.length
    ? Object.keys(rows[0])
    : ["timestamp_utc", "equipment_id", ...canonicalColumns];
  const quote = (text: string) =>
    /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
  return (
    [
      headers.map(quote).join(","),
      ...rows.map((row) => headers.map((name) => quote(row[name])).join(",")),
    ].join("\n") + "\n"
  );
}
