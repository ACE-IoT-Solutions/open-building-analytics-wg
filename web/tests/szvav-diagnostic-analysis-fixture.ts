/** Synthetic metadata only. No scientific request/result fixture, browser or evaluator. */
import {
  installWorkerHooks,
  type WorkerTarget,
} from "../performance/szvav-diagnostic/worker-hooks";
import { summarize } from "../performance/szvav/stats";
import type { Sample } from "../performance/szvav/types";
import type { SavedRule } from "../performance/szvav-diagnostic/wall-analysis";
export function analysisFixture(): SavedRule {
  const ids = [
    "12345678-1234-4123-8123-123456789abc",
    "12345678-1234-4123-8123-123456789abd",
  ];
  const phases = ids.map((instanceId, i) => ({
    instanceId,
    phase: i ? "protocol" : "ui",
  }));
  const types = [
    [
      "evaluate",
      ...Array.from({ length: 19 }, () => [
        "clear",
        "clear",
        "evaluate",
      ]).flat(),
      "export",
    ],
    [
      "boot",
      ...Array.from({ length: 25 }, () => "evaluate"),
      "export",
      "clear",
    ],
  ];
  const targets = types.map((kinds, index) => {
    let registered: ((event: unknown) => unknown) | null = null,
      clock = 0;
    const prototype = Object.defineProperty({}, "onmessage", {
      get: () => registered,
      set: (next) => {
        registered = next;
      },
    });
    const target = Object.assign(Object.create(prototype), {
      performance: { now: () => ++clock, mark: () => {} },
      postMessage: () => {},
    }) as WorkerTarget;
    const observer = installWorkerHooks(target, ids[index]);
    observer.load(() => undefined);
    target.onmessage = (event) => {
      const { id, type } = (event as { data: { id: number; type: string } })
        .data;
      const rpc = observer.rpc(id, type);
      rpc.begin("ready-await");
      rpc.end("ready-await");
      observer.readyObserved();
      if (["evaluate", "boot", "clear"].includes(type))
        rpc.span("release", () => {});
      if (["evaluate", "boot"].includes(type)) {
        rpc.span("preflight", () => {});
        rpc.span("json-parse", () => {});
      }
      if (type === "evaluate") {
        rpc.span("evaluate-owned", () => {});
        rpc.span("snapshot-json", () => {});
        rpc.span("json-parse", () => {});
      }
      if (type === "export") rpc.span("export-json", () => {});
      target.postMessage({ id, result: null });
      rpc.span("cleanup-local", () => {});
    };
    kinds.forEach((type, i) => registered!({ data: { id: i + 1, type } }));
    return {
      targetId: "actual-synthetic-target-" + index,
      metadata: observer.capture,
      coldCPU: { status: "UNQUALIFIED" },
    };
  });
  const calls = types.flatMap((kinds, index) =>
    kinds.map((type, i) => ({ instanceId: ids[index], id: i + 1, type })),
  );
  let mainClock = 0;
  const events = calls.flatMap((call) =>
    ["post-before", "post-after", "receive-before-client"].map((stage) => ({
      instanceId: call.instanceId,
      rpcId: call.id,
      command: call.type,
      stage,
      sequence: ++mainClock,
      now: mainClock * 100,
      outcome: "success" as const,
    })),
  );
  const samples: Sample[] = Array.from({ length: 45 }, (_, i) => ({
    phase: i < 20 ? "ui" : "worker",
    sample: i + 1,
    elapsedMs: 300,
    complete: true,
    token: "synthetic-token-" + i,
    coldScope: "metadata-only",
  }));
  const expected = samples.map((s) => ({
    phase: s.phase,
    sample: s.sample,
    requestSha256: String(s.sample).padStart(64, "0"),
  }));
  let sampleIndex = 0;
  const observedCalls = calls.map((call) => ({
    worker: call.instanceId === ids[0] ? 1 : 2,
    id: call.id,
    type: call.type,
    ...(call.type === "evaluate"
      ? { requestSha256: expected[sampleIndex++].requestSha256 }
      : {}),
  }));
  const snapshots = observedCalls
    .filter((c) => c.type === "evaluate")
    .map((c, i) => ({
      worker: c.worker,
      id: c.id,
      token: samples[i].token!,
      rowCount: 2000,
      segmentCount: 1999,
    }));
  return {
    ruleId: "g36.szvav.fc02",
    samples,
    expected,
    exportsVerified: { ui: true, worker: true },
    main: { instances: ids, phases, calls, events, errors: [], overflow: 0 },
    capture: {
      mode: "wall",
      cpuAttributionAllowed: false,
      errors: [],
      targets,
      protocol: targets.map((t) => ({
        stage: "profiler-stop-ack",
        targetId: t.targetId,
        quiescenceReached: true,
      })),
    },
    result: {
      ruleId: "g36.szvav.fc02",
      diagnosticOnly: true,
      budgetsUnchanged: true,
      wallStageAttributionAllowed: true,
      cpuAttributionAllowed: false,
      privateRustStagesObserved: false,
      proofErrors: [],
      ui: summarize(samples.slice(0, 20), 20, 16.7),
      worker: summarize(samples.slice(20), 25, 5),
      observed: {
        workers: 2,
        evaluateRPCs: 45,
        requestHashes: expected.map((e) => e.requestSha256),
        errors: [],
        calls: observedCalls,
        snapshots,
      },
    },
  };
}
