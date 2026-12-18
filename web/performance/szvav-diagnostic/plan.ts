/** Frozen successful protocol plan, independent of observed reply contents. */
import { LIMITS } from "./events";
import type { Call } from "./prefix";
import type { ExpectedCall } from "./required-stages";
export const COHORT_INDEX =
  "c5e88503d698dbdf3c069d355c8763d7fba1f47b5418ab8b67c179f1ec281fe5";
const uiTypes = [
  "evaluate",
  ...Array.from({ length: 19 }, () => ["clear", "clear", "evaluate"]).flat(),
  "export",
];
const protocolTypes = [
  "boot",
  ...Array.from({ length: 25 }, () => "evaluate"),
  "export",
  "clear",
];
export const CAPACITY_PLAN = {
  rules: 14,
  uiSamples: 20,
  workerSamples: 25,
  warmups: 0,
  observations: 2000,
  rowsPerPanel: 200,
  windowsPerTrial: 0,
  // Conservative two clears even in the first UI trial (actual cold plan has38).
  maximumUiRpcs: 61,
  protocolRpcs: 28,
  // Each eval19 events, boot13, clear/export9;5 startup/ready/registration events.
  uiWorkerEvents: 20 * 19 + 40 * 9 + 9 + 5,
  protocolWorkerEvents: 25 * 19 + 13 + 9 + 9 + 5,
  mainEventsAll14EvenOnOnePage: 14 * (61 + 28) * 3,
};
export function assertCapacity() {
  if (
    LIMITS.workerEvents <
      Math.max(
        CAPACITY_PLAN.uiWorkerEvents,
        CAPACITY_PLAN.protocolWorkerEvents,
      ) ||
    LIMITS.mainEvents < CAPACITY_PLAN.mainEventsAll14EvenOnOnePage ||
    LIMITS.mainCalls < 14 * 89 ||
    LIMITS.instances < 28
  )
    throw Error(
      "HOLD: recorder capacity below original unchanged endpoint plan",
    );
}
export function expectedSuccessContracts(
  calls: Call[],
  phases: { instanceId: string; phase: string }[],
): ExpectedCall[] {
  if (
    phases.length !== 2 ||
    new Set(phases.map((p) => p.instanceId)).size !== 2 ||
    phases.filter((p) => p.phase === "ui").length !== 1 ||
    phases.filter((p) => p.phase === "protocol").length !== 1
  )
    throw Error("Independent UI/protocol instance phase binding differs");
  for (const phase of phases) {
    const expected = phase.phase === "ui" ? uiTypes : protocolTypes;
    const observed = calls.filter((c) => c.instanceId === phase.instanceId);
    if (
      observed.length !== expected.length ||
      observed.some((c, i) => c.id !== i + 1 || c.type !== expected[i])
    )
      throw Error("HOLD: original complete endpoint RPC schedule drift");
  }
  return calls.map((c) => ({ ...c, outcome: "success" }));
}
