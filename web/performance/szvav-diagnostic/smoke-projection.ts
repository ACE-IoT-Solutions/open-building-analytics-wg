/** Display-only projection of an existing independent full envelope; no science. */
import type { NativeResponse } from "../../browser/unitary-szvav-native-fixtures";
export function smokePresentation(full: NativeResponse) {
  const fields = [
    "timestampUtc",
    "state",
    "transitionCount",
    "rawReason",
    "operatorSuppression",
    "heldSeconds",
  ] as const;
  const truths = ["raw", "unsuppressedConfirmed", "confirmed"] as const;
  const means = Object.keys(full.trace.processedMeans).sort();
  const rows = full.trace.timestampUtc.map((_, i) =>
    Object.fromEntries([
      ...fields.map((key) => [key, full.trace[key][i]]),
      ...truths.map((key) => [key, full.result[key][i]]),
      ...means.map((key) => [
        "processedMeans." + key,
        full.trace.processedMeans[key][i],
      ]),
    ]),
  );
  const segments = full.trace.segments;
  return {
    metadata: {
      transportId: full.transportId,
      policyId: full.policyId,
      ruleId: full.ruleId,
      equipmentId: full.equipmentId,
      "result.policyId": full.result.policyId,
    },
    summary: full.result.summary,
    rowCount: rows.length,
    segmentCount: segments.length,
    rowFields: [
      ...fields,
      ...truths,
      ...means.map((key) => "processedMeans." + key),
    ],
    segmentFields: [
      ...new Set(segments.flatMap((segment) => Object.keys(segment))),
    ].sort(),
    rows: { start: 0, rows: rows.slice(0, 200) },
    segments: { start: 0, rows: segments.slice(0, 200) },
  };
}
export function smokeDisplay(value: unknown): string {
  if (value === null) return "null";
  if (typeof value === "number")
    return Object.is(value, -0) ? "-0.0" : String(value);
  if (Array.isArray(value))
    return "[" + value.map(smokeDisplay).join(", ") + "]";
  if (typeof value === "object" && value)
    return (
      "{" +
      Object.entries(value)
        .sort(([left], [right]) => (left < right ? -1 : left > right ? 1 : 0))
        .map(([k, v]) => JSON.stringify(k) + ": " + smokeDisplay(v))
        .join(", ") +
      "}"
    );
  return JSON.stringify(value) ?? "";
}
