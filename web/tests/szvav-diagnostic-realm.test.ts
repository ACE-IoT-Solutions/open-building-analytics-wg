import assert from "node:assert/strict";
import test from "node:test";
import {
  ScriptRealmHandshake,
  type RealmSession,
} from "../performance/szvav-diagnostic/script-realm";
const id = "e9ea7bf6-4767-4010-a7c3-d9c8bfd5542e",
  token = "inspector-token";
const url =
  "http://localhost/assets/unitarySZVAV.worker-abc.js?__oba_szvav_diagnostic=" +
  id;
class Session implements RealmSession {
  listeners = new Map<string, (v: Record<string, unknown>) => void>();
  calls: string[] = [];
  readback: unknown = token;
  exception = false;
  failRemove = false;
  on(method: string, listener: (v: Record<string, unknown>) => void) {
    this.listeners.set(method, listener);
  }
  async send<T = Record<string, unknown>>(
    method: string,
    params?: object,
  ): Promise<T> {
    this.calls.push(method);
    let value: unknown = {};
    if (method === "Debugger.setInstrumentationBreakpoint") {
      assert.deepEqual(params, { instrumentation: "beforeScriptExecution" });
      value = { breakpointId: "bp1" };
    }
    if (method === "Debugger.evaluateOnCallFrame") {
      assert.equal((params as { callFrameId: string }).callFrameId, "frame1");
      value = {
        result: { value: this.readback },
        ...(this.exception ? { exceptionDetails: { text: "refused" } } : {}),
      };
    }
    if (method === "Debugger.removeBreakpoint" && this.failRemove)
      throw Error("remove-refused");
    return value as T;
  }
  parsed(scriptUrl = url) {
    this.listeners.get("Debugger.scriptParsed")!({
      scriptId: "script1",
      url: scriptUrl,
      executionContextId: 7,
      hash: "sourceHash",
    });
  }
  paused(reason = "instrumentation", frames = true) {
    this.listeners.get("Debugger.paused")!({
      reason,
      callFrames: frames
        ? [
            {
              callFrameId: "frame1",
              location: { scriptId: "script1", lineNumber: 0, columnNumber: 0 },
            },
          ]
        : [],
    });
  }
}
test("actual script call-frame token readback precedes breakpoint removal and resume", async () => {
  const s = new Session(),
    h = new ScriptRealmHandshake(s, url, token);
  s.parsed();
  await h.armAndResume(true);
  s.paused();
  const r = await h.finish();
  assert.equal(r.acknowledged, true);
  assert.deepEqual(r.errors, []);
  assert.deepEqual(s.calls, [
    "Debugger.setInstrumentationBreakpoint",
    "Runtime.runIfWaitingForDebugger",
    "Debugger.evaluateOnCallFrame",
    "Debugger.removeBreakpoint",
    "Debugger.resume",
  ]);
  const ack = r.records.find(
    (e) => e.stage === "actual-script-realm-token-ack",
  )!;
  assert.equal(ack.scriptId, "script1");
  assert.equal(ack.executionContextId, 7);
  assert.equal(ack.url, url);
  assert.equal(ack.token, token);
  assert.ok(
    r.records.findIndex((e) => e.stage === "actual-script-realm-token-ack") <
      r.records.findIndex((e) => e.stage === "actual-script-resume-request"),
  );
});
for (const fault of [
  "unknown-script",
  "no-frame",
  "wrong-reason",
  "bad-token",
  "exception",
  "remove-failure",
  "no-pause",
])
  test("script-realm coverage HOLD: " + fault, async () => {
    const s = new Session(),
      h = new ScriptRealmHandshake(s, url, token);
    s.parsed(
      fault === "unknown-script" ? "http://localhost/bootstrap.js" : url,
    );
    if (fault === "bad-token") s.readback = "different";
    if (fault === "exception") s.exception = true;
    if (fault === "remove-failure") s.failRemove = true;
    await h.armAndResume(true);
    if (fault !== "no-pause")
      s.paused(
        fault === "wrong-reason" ? "other" : "instrumentation",
        fault !== "no-frame",
      );
    const r = await h.finish();
    assert.equal(r.acknowledged, false);
    assert.ok(r.errors.length);
    if (["unknown-script", "no-frame", "wrong-reason"].includes(fault))
      assert.ok(!s.calls.includes("Debugger.evaluateOnCallFrame"));
  });
test("profiler acknowledgement and exact diagnostic target required before release", async () => {
  for (const [target, started] of [
    [url, false],
    ["http://localhost/bootstrap.js", true],
  ] as const) {
    const s = new Session(),
      h = new ScriptRealmHandshake(s, target, token);
    await assert.rejects(h.armAndResume(started), /HOLD/);
    assert.deepEqual(s.calls, []);
  }
});
test("unexpected additional pause cannot retrospectively retain coverage", async () => {
  const s = new Session(),
    h = new ScriptRealmHandshake(s, url, token);
  s.parsed();
  await h.armAndResume(true);
  s.paused();
  await h.finish();
  s.paused();
  assert.equal((await h.finish()).acknowledged, false);
  assert.equal(
    s.calls.filter((c) => c === "Debugger.evaluateOnCallFrame").length,
    1,
  );
});
