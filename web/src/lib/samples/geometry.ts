/** Display geometry only. Values and verdicts are supplied by the source/worker. */
export function reading(raw: string | undefined): number {
  if (raw === undefined || !raw.trim()) return NaN;
  const value = Number(raw);
  return Number.isFinite(value) ? value : NaN;
}
export function displayUnit(unit: string, imperial: boolean) {
  return imperial ? ({ "°C": "°F", Pa: "in. w.g." }[unit] ?? unit) : unit;
}
export function displayNumber(value: number, unit: string, imperial: boolean) {
  if (!imperial) return value;
  if (unit === "°C") return value * 1.8 + 32;
  if (unit === "Pa") return value / 249.08891;
  return value;
}
export function extent(
  values: number[],
  domain?: [number, number],
): [number, number] {
  if (domain) return domain;
  const finite = values.filter(Number.isFinite);
  if (!finite.length) return [0, 1];
  const low = Math.min(...finite),
    high = Math.max(...finite);
  const pad = (high - low || Math.max(Math.abs(high) * 0.1, 1)) * 0.18;
  return [low - pad, high + pad];
}
export function nearestSample(times: readonly number[], time: number): number {
  if (!times.length) return 0;
  let index = 0;
  for (let i = 1; i < times.length; i++)
    if (Math.abs(times[i] - time) < Math.abs(times[index] - time)) index = i;
  return index;
}
export function heldPath(
  times: readonly number[],
  values: readonly number[],
  maxGap: number,
  x: (time: number) => number,
  y: (value: number) => number,
) {
  let path = "";
  for (let i = 0; i < times.length; i++) {
    if (!Number.isFinite(values[i])) continue;
    const connected =
      i > 0 &&
      Number.isFinite(values[i - 1]) &&
      times[i] - times[i - 1] <= maxGap;
    path += `${connected ? "V" : `M${x(times[i])},`}${y(values[i])} `;
    if (i + 1 < times.length && times[i + 1] - times[i] <= maxGap)
      path += `H${x(times[i + 1])} `;
  }
  return path.trim();
}
export function flagLabel(value: number | undefined) {
  return value === 1 ? "Flagged" : value === 0 ? "Clear" : "Not assessed";
}
