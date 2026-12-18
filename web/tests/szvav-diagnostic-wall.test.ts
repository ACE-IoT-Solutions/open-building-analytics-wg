import test from "node:test";
import assert from "node:assert/strict";
import { startWorkerSampling } from "../performance/szvav-diagnostic/worker-start";
import {
  assertWallCaptureScope,
  wallStageCredit,
} from "../performance/szvav-diagnostic/wall-contract";
import type { RealmSession } from "../performance/szvav-diagnostic/script-realm";
class Session implements RealmSession {
  calls: string[] = [];
  on() {
    throw Error("Wall start must not install paused-script event hooks");
  }
  async send<T = Record<string, unknown>>(method: string): Promise<T> {
    this.calls.push(method);
    return {} as T;
  }
}
test("wall setup records profiler acknowledgement without debugger/breakpoint/token hooks", async () => {
  const session = new Session();
  await startWorkerSampling(session, undefined, () =>
    session.calls.push("profiler-ack"),
  );
  assert.deepEqual(session.calls, [
    "Runtime.enable",
    "Profiler.enable",
    "Profiler.setSamplingInterval",
    "Profiler.start",
    "profiler-ack",
    "Runtime.runIfWaitingForDebugger",
  ]);
  assert.ok(
    !session.calls.some(
      (c) => c.startsWith("Debugger.") || c === "Runtime.evaluate",
    ),
  );
});
test("retained separate realm mode only arms after actual profiler acknowledgement", async () => {
  const session = new Session();
  await startWorkerSampling(
    session,
    {
      async armAndResume(started) {
        assert.equal(started, true);
        session.calls.push("realm-arm");
      },
    },
    () => session.calls.push("profiler-ack"),
  );
  assert.ok(
    session.calls.indexOf("profiler-ack") < session.calls.indexOf("realm-arm"),
  );
});
const valid = {
  mode: "wall",
  cpuAttributionAllowed: false,
  targets: [{ coldCPU: { status: "UNQUALIFIED" } }],
};
test("complete wall scope explicitly leaves all CPU attribution unqualified", () =>
  assert.doesNotThrow(() => assertWallCaptureScope(valid)));
for (const bad of [
  { ...valid, mode: "script-realm" },
  { ...valid, cpuAttributionAllowed: true },
  { ...valid, targets: [] },
  {
    ...valid,
    targets: [{ coldCPU: { status: "original-worker-body-covered" } }],
  },
  {
    ...valid,
    targets: [
      {
        coldCPU: { status: "UNQUALIFIED" },
        scriptRealm: { acknowledged: true },
      },
    ],
  },
])
  test(
    "wall scope refuses accidental CPU/realm credit: " + JSON.stringify(bad),
    () => assert.throws(() => assertWallCaptureScope(bad), /HOLD/),
  );
test("wall attribution requires every independent output/sample/boot/export proof, irrespective of budget results", () => {
  assert.equal(wallStageCredit([], true, true), true);
  assert.equal(wallStageCredit(["prefix"], true, true), false);
  assert.equal(wallStageCredit([], false, true), false);
  assert.equal(wallStageCredit([], true, false), false);
  assert.equal(wallStageCredit([], true, true, "boot-refusal"), false);
  assert.equal(
    wallStageCredit([], true, true, undefined, "export-refusal"),
    false,
  );
});
