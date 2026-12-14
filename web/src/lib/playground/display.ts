import type { RuleOutput } from "../runtime";
import type { Display } from "./types";
/** Exact native interval geometry for a bounded row window. Full results stay in the worker. */
export function displayWindow(
  timestamps: Float64Array,
  values: Float64Array,
  output: RuleOutput,
  role: string,
  unit: string,
  start: number,
  maxGap: number,
  cadenceSeconds?: number,
): Display {
  start = Math.max(
    0,
    Math.min(Math.floor(start), Math.max(0, timestamps.length - 2)),
  );
  const end = Math.min(timestamps.length - 1, start + 1000);
  const times = Array.from(timestamps.subarray(start, end + 1));
  const samples = Array.from(values.subarray(start, end + 1));
  const finite = samples.filter(Number.isFinite),
    low = finite.length ? Math.min(...finite) : 0,
    high = finite.length ? Math.max(...finite) : 1;
  const scale = Number.isFinite(high - low)
    ? 1
    : Math.max(Math.abs(low), Math.abs(high));
  const span = times.at(-1)! - times[0] || 1;
  const x = (t: number) => 60 + 690 * ((t - times[0]) / span);
  const y = (v: number) =>
    155 - 120 * ((v / scale - low / scale) / (high / scale - low / scale || 1));
  const signal = samples
    .map((v, i) =>
      !Number.isFinite(v)
        ? ""
        : `${i && Number.isFinite(samples[i - 1]) && times[i] - times[i - 1] <= maxGap && (cadenceSeconds === undefined || times[i] - times[i - 1] === cadenceSeconds) ? "L" : "M"}${x(times[i])},${y(v)}`,
    )
    .join(" ");
  const paths = new Map<string, string[]>();
  const native = output.timeline;
  for (let i = 0; i + 1 < native.timestamps.length; i++) {
    const left = Math.max(native.timestamps[i], times[0]),
      right = Math.min(native.timestamps[i + 1], times.at(-1)!);
    if (right <= left) continue;
    const delta = native.timestamps[i + 1] - native.timestamps[i];
    const gap =
      delta > maxGap ||
      (cadenceSeconds !== undefined && delta !== cadenceSeconds);
    for (const [name, states, top] of [
      ["raw", native.raw, 190],
      ["confirmed", native.confirmed, 225],
    ] as const) {
      const state =
        gap || states[i] < 0 ? "unknown" : states[i] === 1 ? "fault" : "pass";
      const key = `${name}-${state}`,
        width = x(right) - x(left);
      if (!paths.has(key)) paths.set(key, []);
      paths.get(key)!.push(`M${x(left)},${top}h${width}v22h${-width}Z`);
    }
  }
  return {
    times,
    values: samples,
    role,
    unit,
    signal,
    bands: [...paths].map(([state, items]) => ({
      state,
      path: items.join(" "),
    })),
    displayed: samples.length,
    total: timestamps.length,
    start,
    end,
  };
}
