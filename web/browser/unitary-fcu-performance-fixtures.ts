/** Mechanical healthy hand extensions; independently reviewed before execution.
 * FC1 first60 rows/segments warm up; then transitionCount0. FC2/3 S=SP20.
 * FC4:4<sqrt(3²+4²)-.5=4.5. FC5:5<5+.5. W=0. No mode/test cuts.
 * 1999 holds60 =>active119940; FC1covered116340, others119940; fault0/pass.
 */
import { fcuCases } from "./unitary-fcu-fixtures";
export function fcuPerformance(slug: number, revision = 0) {
  const witness = fcuCases.find((row) =>
    row.id.endsWith(`fc0${slug}-healthy`),
  )!;
  const base = JSON.parse(witness.request);
  const hand = witness.expected as {
    result: Record<string, unknown>;
    trace: Record<string, unknown> & {
      processedMeans: Record<string, unknown[]>;
      segments: Record<string, unknown>[];
    };
  };
  const n = 2000;
  const timestampUtc = Array.from({ length: n }, (_, i) =>
    new Date((i + revision) * 60000).toISOString().replace("Z", "000Z"),
  );
  const requestJson = JSON.stringify({
    ...base,
    timestampsUtc: timestampUtc,
    columns: Object.fromEntries(
      Object.entries(base.columns as Record<string, unknown[]>).map(
        ([key, values]) => [key, Array(n).fill(values[0])],
      ),
    ),
  });
  const truth = Array.from({ length: n }, (_, i) =>
    slug === 1 && i < 60 ? null : false,
  );
  const arrays = Object.fromEntries(
    Object.entries(hand.trace)
      .filter(([, value]) => Array.isArray(value))
      .map(([key, values]) => [key, Array(n).fill((values as unknown[])[0])]),
  );
  const expected = {
    ...witness.expected,
    result: {
      ...hand.result,
      raw: truth,
      unsuppressedConfirmed: truth,
      confirmed: truth,
      summary: {
        status: "pass",
        reason: null,
        activeSeconds: 119940,
        coveredSeconds: slug === 1 ? 116340 : 119940,
        faultSeconds: 0,
      },
    },
    trace: {
      ...arrays,
      timestampUtc,
      transitionCount: Array.from({ length: n }, (_, i) =>
        slug === 1 && i >= 60 ? 0 : null,
      ),
      rawReason: Array.from({ length: n }, (_, i) =>
        slug === 1 && i < 60 ? "transition_history_warmup" : null,
      ),
      heldSeconds: Array.from({ length: n }, (_, i) => (i === n - 1 ? 0 : 60)),
      processedMeans: Object.fromEntries(
        Object.entries(hand.trace.processedMeans).map(([key, values]) => [
          key,
          Array(n).fill(values[0]),
        ]),
      ),
      segments: Array.from({ length: n - 1 }, (_, sourceRow) => ({
        ...hand.trace.segments[slug === 1 && sourceRow >= 60 ? 60 : 0],
        sourceRow,
      })),
    },
  };
  const rows = Array.from({ length: 200 }, (_, i) =>
    Object.fromEntries([
      ...Object.entries(expected.trace)
        .filter(([key, value]) => key !== "segments" && Array.isArray(value))
        .map(([key, value]) => [key, (value as unknown[])[i]]),
      ...(["raw", "unsuppressedConfirmed", "confirmed"] as const).map((key) => [
        key,
        expected.result[key][i],
      ]),
      ...Object.entries(expected.trace.processedMeans).map(([key, values]) => [
        "processedMeans." + key,
        values[i],
      ]),
    ]),
  );
  return {
    ruleId: witness.ruleId,
    revision,
    requestJson,
    expected,
    rows,
    segments: expected.trace.segments.slice(0, 200),
  };
}
