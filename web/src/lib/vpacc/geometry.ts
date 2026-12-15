import type { Row, Snapshot } from "./protocol";
/** Display geometry only: source reasons control breaks, never recomputed readiness. */
export function geometry(rows: Row[], limits: Snapshot["limits"]) {
  const values = rows.flatMap((row) => [row.upperCusum, row.lowerCusum]);
  if (limits) values.push(limits.upper, limits.lower);
  const magnitude = Math.max(...values.map((value) => Math.abs(value)), 0) || 1;
  const low = Math.min(...values.map((value) => value / magnitude), 0),
    high = Math.max(...values.map((value) => value / magnitude), 0);
  const x = (offset: number) =>
    45 + (offset / Math.max(1, rows.length - 1)) * 710;
  const y = (value: number) =>
    high === low ? 105 : 20 + ((high - value / magnitude) / (high - low)) * 155;
  function path(key: "upperCusum" | "lowerCusum") {
    let text = "",
      previous = false;
    for (let index = 0; index < rows.length; index++) {
      const row = rows[index],
        known = row.rowReason === null;
      const connect = previous && known && row.resetReasons.length === 0;
      text += `${connect ? "L" : "M"}${x(index)},${y(row[key])}`;
      previous = known;
    }
    return text;
  }
  return { x, y, upper: path("upperCusum"), lower: path("lowerCusum") };
}
export function display(value: unknown): string {
  return value === null || value === undefined
    ? "unknown"
    : Object.is(value, -0)
      ? "-0.0"
      : typeof value === "string"
        ? value
        : JSON.stringify(value);
}
