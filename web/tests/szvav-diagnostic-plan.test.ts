import assert from "node:assert/strict";
import test from "node:test";
import {
  assertCapacity,
  CAPACITY_PLAN,
  expectedSuccessContracts,
} from "../performance/szvav-diagnostic/plan";
import type { Call } from "../performance/szvav-diagnostic/prefix";
const phases = [
  { instanceId: "ui", phase: "ui" },
  { instanceId: "protocol", phase: "protocol" },
];
function calls(): Call[] {
  return phases.flatMap(({ instanceId, phase }) => {
    const types =
      phase === "ui"
        ? [
            "evaluate",
            ...Array.from({ length: 19 }, () => [
              "clear",
              "clear",
              "evaluate",
            ]).flat(),
            "export",
          ]
        : [
            "boot",
            ...Array.from({ length: 25 }, () => "evaluate"),
            "export",
            "clear",
          ];
    return types.map((type, i) => ({ instanceId, id: i + 1, type }));
  });
}
test("original cold UI59 and separate boot-ready protocol28 independently require success", () => {
  const contract = expectedSuccessContracts(calls(), phases);
  assert.equal(contract.length, 87);
  assert.equal(contract.filter((c) => c.type === "evaluate").length, 45);
  assert.ok(contract.every((c) => c.outcome === "success"));
});
test("recorder bounds cover both complete original endpoints, separately per worker", () => {
  assertCapacity();
  assert.equal(CAPACITY_PLAN.uiWorkerEvents, 754);
  assert.equal(CAPACITY_PLAN.protocolWorkerEvents, 511);
  assert.equal(CAPACITY_PLAN.mainEventsAll14EvenOnOnePage, 3738);
  assert.equal(CAPACITY_PLAN.windowsPerTrial, 0);
});
for (const change of [
  "extra-window",
  "missing-sample",
  "wrong-instance",
  "late-phase",
  "missing-boot",
])
  test(`complete independent endpoint refuses ${change}`, () => {
    const observed = calls(),
      metadata = structuredClone(phases);
    if (change === "extra-window")
      observed.push({ instanceId: "ui", id: 60, type: "window" });
    if (change === "missing-sample") observed.splice(3, 1);
    if (change === "wrong-instance") observed[0].instanceId = "protocol";
    if (change === "late-phase") metadata[0].phase = "unassigned";
    if (change === "missing-boot") observed.splice(59, 1);
    assert.throws(() => expectedSuccessContracts(observed, metadata));
  });
