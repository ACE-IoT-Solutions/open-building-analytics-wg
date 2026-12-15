import type { Observation } from "./protocol";
/** Pure observation-index display scaling. No time, weather or fault calculations. */
export function inputGeometry(
  points: Pick<Observation, "index" | "values">[],
  column: string,
) {
  const finite = points.flatMap((point) =>
    typeof point.values[column] === "number" &&
    Number.isFinite(point.values[column])
      ? [point.values[column] as number]
      : [],
  );
  const magnitude = Math.max(...finite.map((value) => Math.abs(value)), 0) || 1;
  const scaled = finite.map((value) => value / magnitude);
  const low = Math.min(...scaled, 0),
    high = Math.max(...scaled, 0);
  // Leave a separate gutter for the full raw/confirmed row labels.
  const x = (offset: number) =>
    108 + (offset / Math.max(1, points.length - 1)) * 667;
  const y = (value: number) =>
    high === low ? 100 : 25 + ((high - value / magnitude) / (high - low)) * 125;
  const paths: string[] = [],
    dots: { index: number; x: number; y: number }[] = [];
  let segment = "";
  for (let offset = 0; offset < points.length; offset++) {
    const point = points[offset],
      value = point.values[column];
    if (typeof value !== "number" || !Number.isFinite(value)) {
      if (segment) paths.push(segment);
      segment = "";
      continue;
    }
    const px = x(offset),
      py = y(value);
    dots.push({ index: point.index, x: px, y: py });
    segment += `${segment ? "L" : "M"}${px},${py}`;
  }
  if (segment) paths.push(segment);
  return { paths, dots, x };
}
export function displayValue(value: unknown): string {
  if (value === null || value === undefined) return "null (missing)";
  if (Object.is(value, -0)) return "-0.0";
  return typeof value === "string" ? value : JSON.stringify(value);
}
