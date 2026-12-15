/** Literal CSV data transport; expected outputs are never read by this adapter. */
import type { EconomizerVector } from "../generated/cards";
import { cell } from "../playground/csv";
export function literalCsv(rows: Record<string, string>[]): string {
  const headers = rows.length ? Object.keys(rows[0]) : ["timestamp_utc"];
  if (
    rows.some(
      (row) =>
        headers.some((name) => typeof row[name] !== "string") ||
        Object.keys(row).length !== headers.length,
    )
  )
    throw new Error(
      "Literal CSV records must retain their exact source columns and text.",
    );
  return (
    [
      headers.map(cell).join(","),
      ...rows.map((row) => headers.map((name) => cell(row[name])).join(",")),
    ].join("\n") + "\n"
  );
}
export function exampleFiles(
  vector: EconomizerVector & { weather?: Record<string, string>[] },
) {
  return {
    history: new File(
      [literalCsv(vector.input)],
      `${vector.case.id}-input.csv`,
      { type: "text/csv" },
    ),
    weather:
      vector.weather === undefined
        ? undefined
        : new File(
            [literalCsv(vector.weather)],
            `${vector.case.id}-weather.csv`,
            { type: "text/csv" },
          ),
  };
}
