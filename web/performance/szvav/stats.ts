import type { Sample } from "./types";
/** Every attempt participates; incomplete attempts can never qualify as passes. */
export function summarize(samples: Sample[], count: number, budgetMs: number) {
  if (samples.length !== count) throw Error("Missing original attempts");
  const sorted = samples.map((s) => s.elapsedMs).sort((a, b) => a - b);
  const p95 = sorted[Math.ceil(count * 0.95) - 1];
  return {
    samples,
    warmups: 0,
    count,
    p95,
    median: sorted[Math.floor(count / 2)],
    maximum: sorted[count - 1],
    budgetMs,
    allComplete: samples.every((s) => s.complete),
    pass: samples.every((s) => s.complete) && p95 < budgetMs,
  };
}
