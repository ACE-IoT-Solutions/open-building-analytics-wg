/** Independently reviewed hand extension of the frozen fc02-healthy three-row case.
 * Keep every original parameter and binding. Heating state1, W_S=0, S=SP=20:
 * no raw fault, no suppression, means20 ready at every row. Each original60s
 * interval is active and covered, fault0; final hold0, no synthetic cut events.
 * 100k rows ->99999 observation segments ->5999940 active/covered seconds.
 */
import { fcuCases } from "./unitary-fcu-fixtures";
export function fcuCapacity(count = 100000) {
  const original = fcuCases.find((row) => row.id.endsWith("fc02-healthy"))!;
  const base = JSON.parse(original.request) as {
    transportId: string;
    policyId: string;
    equipmentId: string;
    columns: Record<string, unknown[]>;
    timestampsUtc: string[];
  };
  const timestampUtc = Array.from({ length: count }, (_, i) =>
    new Date(i * 60000).toISOString().replace("Z", "000Z"),
  );
  const requestJson = JSON.stringify({
    ...base,
    timestampsUtc: timestampUtc,
    columns: Object.fromEntries(
      Object.entries(base.columns).map(([key, values]) => [
        key,
        Array(count).fill(values[0]),
      ]),
    ),
  });
  const state = { state: 1, reason: null };
  const expected = {
    transportId: base.transportId,
    policyId: base.policyId,
    ruleId: original.ruleId,
    equipmentId: base.equipmentId,
    result: {
      policyId: base.policyId,
      raw: Array(count).fill(false),
      unsuppressedConfirmed: Array(count).fill(false),
      confirmed: Array(count).fill(false),
      summary: {
        status: "pass",
        reason: null,
        activeSeconds: (count - 1) * 60,
        coveredSeconds: (count - 1) * 60,
        faultSeconds: 0,
      },
    },
    trace: {
      timestampUtc,
      state: Array(count).fill(state),
      transitionCount: Array(count).fill(null),
      rawReason: Array(count).fill(null),
      operatorSuppression: Array(count).fill(false),
      heldSeconds: Array.from({ length: count }, (_, i) =>
        i === count - 1 ? 0 : 60,
      ),
      processedMeans: {
        S: Array(count).fill({ value: 20, ready: true, reason: null }),
      },
      segments: Array.from({ length: count - 1 }, (_, sourceRow) => ({
        sourceRow,
        state,
        raw: false,
        unsuppressedConfirmed: false,
        confirmed: false,
        operatorSuppression: false,
        reason: null,
        activeSeconds: 60,
        coveredSeconds: 60,
        faultSeconds: 0,
        startOffsetSeconds: 0,
        endOffsetSeconds: 60,
        event: "observation",
      })),
    },
  };
  return { ruleId: original.ruleId, requestJson, expected };
}
