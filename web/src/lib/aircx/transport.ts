/** Exact clock/JSON/CSV transport only. No C6 qualification or assessment logic. */
import { parseCsv, scalar } from "../playground/csv";
import type { AircxVector } from "../generated/cards";
export type AircxBinding = AircxVector["case"]["binding"];
export interface AircxFrame {
  columns: string[];
  rows: {
    timestampUtc?: string;
    epochMicroseconds?: string;
    values: Record<string, unknown>;
  }[];
}
export function exactJson(value: unknown, indent = 0, depth = 0): string {
  if (typeof value === "number") {
    if (!Number.isFinite(value))
      throw new Error("JSON transport requires finite numbers.");
    return Object.is(value, -0) ? "-0.0" : JSON.stringify(value);
  }
  if (value === undefined)
    throw new Error("Undefined is not JSON transport data.");
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  const pad = indent ? "\n" + " ".repeat(indent * (depth + 1)) : "";
  const endPad = indent ? "\n" + " ".repeat(indent * depth) : "";
  const entries = Array.isArray(value)
    ? value.map((item) => exactJson(item, indent, depth + 1))
    : Object.entries(value).map(
        ([key, item]) =>
          `${JSON.stringify(key)}:${indent ? " " : ""}${exactJson(item, indent, depth + 1)}`,
      );
  const content = entries.length ? pad + entries.join("," + pad) + endPad : "";
  return Array.isArray(value) ? `[${content}]` : `{${content}}`;
}
export function exampleFrame(input: AircxVector["case"]["input"]): AircxFrame {
  if ("rows" in input) return structuredClone(input) as AircxFrame;
  const total = input.blocks.reduce((sum, block) => sum + block.repeat, 0);
  if (total > 250_000)
    throw new Error("This local viewer supports at most 250,000 observations.");
  const rows: AircxFrame["rows"] = [];
  for (const block of input.blocks) {
    if (typeof block.startMicroseconds !== "string")
      throw new Error(
        "Reviewed RLE transport requires an exact microsecond start; use expanded UTC rows otherwise.",
      );
    const start = BigInt(block.startMicroseconds),
      step = BigInt(block.stepMicroseconds);
    for (let index = 0; index < block.repeat; index++)
      rows.push({
        epochMicroseconds: (start + step * BigInt(index)).toString(),
        values: structuredClone(block.values),
      });
  }
  return { columns: [...input.columns], rows };
}
/** Preserve caller literal text; validation may inspect it but never round-trip it. */
export function requestJson(
  frame: string,
  binding: string,
  parameters: string,
): string {
  for (const [label, text] of [
    ["frame", frame],
    ["binding", binding],
    ["parameters", parameters],
  ]) {
    try {
      JSON.parse(text);
    } catch {
      throw new Error(`Invalid ${label} JSON.`);
    }
  }
  return `{"frame":${frame},"aircx_binding":${binding},"parameters":${parameters}}`;
}
export function csvFrame(
  bytes: ArrayBuffer,
  clockColumn: string,
  clockKind: "utc" | "micros",
  identityColumn: string,
): { json: string; rowCount: number; columns: string[] } {
  if (identityColumn && identityColumn === clockColumn)
    throw new Error(
      "Declare a separate identity column in the explicit binding.",
    );
  const csv = parseCsv(bytes),
    clockIndex = csv.headers.indexOf(clockColumn);
  if (clockIndex < 0) throw new Error("Select an existing CSV clock column.");
  if (identityColumn && !csv.headers.includes(identityColumn))
    throw new Error("The bound identity column is absent from the CSV.");
  const columns = csv.headers.filter((_, index) => index !== clockIndex);
  const rows = csv.rows.map((cells) => {
    const values = csv.headers.flatMap((name, index) => {
      if (index === clockIndex) return [];
      const text = cells[index],
        value = scalar(text);
      const token =
        name === identityColumn
          ? JSON.stringify(text)
          : text === ""
            ? "null"
            : Number.isFinite(value)
              ? exactJson(value)
              : JSON.stringify(text);
      return [`${JSON.stringify(name)}:${token}`];
    });
    return `{${JSON.stringify(clockKind === "utc" ? "timestampUtc" : "epochMicroseconds")}:${JSON.stringify(cells[clockIndex])},"values":{${values.join(",")}}}`;
  });
  return {
    json: `{"columns":${JSON.stringify(columns)},"rows":[${rows.join(",")}]}`,
    rowCount: rows.length,
    columns,
  };
}
