/** Pure saved-metadata analysis: no browser/native/network calls or shared-clock assumption. */
import assert from "node:assert/strict";
import type { Capture, Event } from "./events";
import type { Call } from "./prefix";
import { validateBoundCapture } from "./prefix";
import { expectedSuccessContracts } from "./plan";
import { assertWallCaptureScope } from "./wall-contract";
import { summarize } from "../szvav/stats";
import type { Sample } from "../szvav/types";
export interface ExpectedSample {
  phase: "ui" | "worker";
  sample: number;
  requestSha256: string;
}
export interface Interval {
  rpcId: number | null;
  stage: string;
  occurrence: number;
  beginSequence: number;
  endSequence: number;
  durationMs: number;
}
export interface SavedRule {
  ruleId: string;
  samples: Sample[];
  expected: ExpectedSample[];
  exportsVerified: { ui: boolean; worker: boolean };
  main: {
    instances: string[];
    phases: { instanceId: string; phase: string }[];
    calls: Call[];
    events: Event[];
    errors: string[];
    overflow: number;
  };
  capture: {
    mode: string;
    cpuAttributionAllowed: boolean;
    errors: string[];
    protocol: {
      stage: string;
      targetId: string;
      quiescenceReached?: boolean;
    }[];
    targets: {
      targetId: string;
      metadata: Capture;
      coldCPU: { status: string };
      scriptRealm?: unknown;
    }[];
  };
  result: {
    ruleId: string;
    diagnosticOnly: boolean;
    budgetsUnchanged: boolean;
    wallStageAttributionAllowed: boolean;
    cpuAttributionAllowed: boolean;
    privateRustStagesObserved: boolean;
    proofErrors: string[];
    workerBootError?: string;
    workerExportError?: string;
    ui: ReturnType<typeof summarize>;
    worker: ReturnType<typeof summarize>;
    observed: {
      workers: number;
      evaluateRPCs: number;
      requestHashes: string[];
      errors: unknown[];
      calls: {
        worker: number;
        id: number;
        type: string;
        requestSha256?: string;
      }[];
      snapshots: {
        worker: number;
        id: number;
        token: string;
        rowCount: number;
        segmentCount: number;
      }[];
    };
  };
}
function monotonic(events: Event[]) {
  for (const [i, event] of events.entries()) {
    assert.ok(Number.isFinite(event.now), "Nonfinite local clock");
    if (i) assert.ok(event.now >= events[i - 1].now, "Reversed local clock");
  }
}
export function localIntervals(events: Event[]): Interval[] {
  monotonic(events);
  const stacks = new Map<
    number | null,
    { event: Event; stage: string; occurrence: number }[]
  >();
  const counts = new Map<string, number>(),
    intervals: Interval[] = [];
  for (const event of events) {
    const stack = stacks.get(event.rpcId) ?? [];
    if (event.stage.endsWith(":begin")) {
      const stage = event.stage.slice(0, -6),
        key = String(event.rpcId) + ":" + stage;
      const occurrence = (counts.get(key) ?? 0) + 1;
      counts.set(key, occurrence);
      stack.push({ event, stage, occurrence });
    } else if (event.stage.endsWith(":end")) {
      const start = stack.pop();
      assert.ok(start, "Missing local stage begin");
      assert.equal(
        start.stage,
        event.stage.slice(0, -4),
        "Reordered local stage",
      );
      intervals.push({
        rpcId: event.rpcId,
        stage: start.stage,
        occurrence: start.occurrence,
        beginSequence: start.event.sequence,
        endSequence: event.sequence,
        durationMs: event.now - start.event.now,
      });
    }
    stacks.set(event.rpcId, stack);
  }
  assert.ok(
    [...stacks.values()].every((stack) => stack.length === 0),
    "Unclosed local stage",
  );
  return intervals.sort((a, b) => a.beginSequence - b.beginSequence);
}
export function analyzeWallRule(input: SavedRule) {
  const { result, main, capture, expected, samples } = input;
  assert.equal(result.ruleId, input.ruleId);
  assert.equal(result.diagnosticOnly, true);
  assert.equal(result.budgetsUnchanged, true);
  assert.equal(result.wallStageAttributionAllowed, true);
  assert.equal(result.cpuAttributionAllowed, false);
  assert.equal(result.privateRustStagesObserved, false);
  assert.deepEqual(result.proofErrors, []);
  assert.ok(!result.workerBootError && !result.workerExportError);
  assert.deepEqual(
    input.exportsVerified,
    { ui: true, worker: true },
    "Both independent full phase exports required",
  );
  assert.equal(expected.length, 45);
  assert.equal(samples.length, 45);
  for (const [i, item] of expected.entries()) {
    assert.equal(item.sample, i + 1);
    assert.equal(item.phase, i < 20 ? "ui" : "worker");
    assert.match(item.requestSha256, /^[a-f0-9]{64}$/);
    assert.equal(samples[i].sample, item.sample);
    assert.equal(samples[i].phase, item.phase);
    assert.equal(samples[i].complete, true);
    assert.ok(!samples[i].error);
    assert.ok(
      Number.isFinite(samples[i].elapsedMs) && samples[i].elapsedMs >= 0,
    );
    assert.equal(typeof samples[i].token, "string");
    assert.ok(samples[i].token);
  }
  assert.equal(new Set(samples.map((s) => s.token)).size, 45);
  const ui = summarize(samples.slice(0, 20), 20, 16.7),
    worker = summarize(samples.slice(20), 25, 5);
  assert.deepEqual(
    result.ui,
    ui,
    "UI reported statistics differ from ALL original samples",
  );
  assert.deepEqual(
    result.worker,
    worker,
    "Worker reported statistics differ from ALL original samples",
  );
  assertWallCaptureScope(capture);
  assert.deepEqual(capture.errors, []);
  const contracts = expectedSuccessContracts(main.calls, main.phases);
  const bindings = capture.targets.map((t) => ({
    instanceId: t.metadata.instanceId,
    targetId: t.targetId,
    capture: t.metadata,
  }));
  validateBoundCapture(main, bindings, 2, contracts);
  const uiId = main.phases.find((p) => p.phase === "ui")!.instanceId,
    protocolId = main.phases.find((p) => p.phase === "protocol")!.instanceId;
  assert.deepEqual(
    main.calls.map((c) => c.instanceId),
    [...Array(59).fill(uiId), ...Array(28).fill(protocolId)],
    "Original global call order drift",
  );
  const stops = capture.protocol.filter((e) => e.stage === "profiler-stop-ack");
  assert.equal(stops.length, 2);
  for (const t of capture.targets)
    assert.equal(
      stops.filter(
        (e) => e.targetId === t.targetId && e.quiescenceReached === true,
      ).length,
      1,
    );
  const observed = result.observed;
  assert.equal(observed.workers, 2);
  assert.equal(observed.evaluateRPCs, 45);
  assert.deepEqual(observed.errors, []);
  assert.deepEqual(
    observed.requestHashes,
    expected.map((e) => e.requestSha256),
  );
  assert.equal(observed.calls.length, main.calls.length);
  assert.equal(observed.snapshots.length, 45);
  for (const [i, c] of main.calls.entries()) {
    const recorded = observed.calls[i];
    assert.equal(recorded.id, c.id);
    assert.equal(recorded.type, c.type);
    assert.equal(recorded.worker, c.instanceId === uiId ? 1 : 2);
  }
  const evaluations = main.calls.filter((c) => c.type === "evaluate");
  for (const [i, c] of evaluations.entries()) {
    const observedCall = observed.calls.find(
      (o) => o.id === c.id && o.worker === (c.instanceId === uiId ? 1 : 2),
    )!;
    assert.equal(
      observedCall.requestSha256,
      expected[i].requestSha256,
      "Request join differs from frozen sample order",
    );
    const snap = observed.snapshots[i];
    assert.equal(snap.worker, c.instanceId === uiId ? 1 : 2);
    assert.equal(snap.id, c.id);
    assert.equal(snap.token, samples[i].token);
    assert.equal(snap.rowCount, 2000);
    assert.equal(snap.segmentCount, 1999);
  }
  monotonic(main.events);
  const groups = capture.targets.map((target) => {
    assert.deepEqual(
      target.metadata.events
        .filter((e) => e.rpcId === null)
        .map((e) => e.stage),
      [
        "prelude-installed",
        "native-init-call:begin",
        "native-init-call:end",
        "handler-registered",
        "native-ready-observed",
      ],
      "Unknown/missing global stage; no invented private-stage attribution",
    );
    return {
      instanceId: target.metadata.instanceId,
      targetId: target.targetId,
      intervals: localIntervals(target.metadata.events),
      events: target.metadata.events,
    };
  });
  const records = evaluations.map((call, i) => {
    const own = groups.find((g) => g.instanceId === call.instanceId)!;
    const start = main.events.find(
      (e) =>
        e.instanceId === call.instanceId &&
        e.rpcId === call.id &&
        e.stage === "post-before",
    )!;
    const receive = main.events.find(
      (e) =>
        e.instanceId === call.instanceId &&
        e.rpcId === call.id &&
        e.stage === "receive-before-client",
    )!;
    const entry = own.events.find(
      (e) => e.rpcId === call.id && e.stage === "handler-entry",
    )!;
    const end = own.events.find(
      (e) => e.rpcId === call.id && e.stage === "cleanup-local:end",
    )!;
    return {
      ruleId: input.ruleId,
      phase: samples[i].phase,
      sample: samples[i].sample,
      instanceId: call.instanceId,
      targetId: own.targetId,
      rpcId: call.id,
      originalElapsedMs: samples[i].elapsedMs,
      coldScope: samples[i].coldScope,
      mainEvaluateRoundTripMs: receive.now - start.now,
      workerHandlerWallMs: end.now - entry.now,
      workerIntervals: own.intervals.filter((v) => v.rpcId === call.id),
      wallStageAttributionAllowed: true,
      cpuAttributionAllowed: false,
    };
  });
  const stageGroups = new Map<
    string,
    {
      phase: string;
      command: string;
      stage: string;
      occurrence: number;
      durationsMs: number[];
    }
  >();
  for (const group of groups) {
    const phase = main.phases.find(
      (p) => p.instanceId === group.instanceId,
    )!.phase;
    for (const interval of group.intervals) {
      const command =
        interval.rpcId === null
          ? "global"
          : contracts.find(
              (c) =>
                c.instanceId === group.instanceId && c.id === interval.rpcId,
            )!.type;
      const key = JSON.stringify([
        phase,
        command,
        interval.stage,
        interval.occurrence,
      ]);
      const entry = stageGroups.get(key) ?? {
        phase,
        command,
        stage: interval.stage,
        occurrence: interval.occurrence,
        durationsMs: [],
      };
      entry.durationsMs.push(interval.durationMs);
      stageGroups.set(key, entry);
    }
  }
  const stageSummaries = [...stageGroups.values()].map((group) => {
    const sorted = [...group.durationsMs].sort((a, b) => a - b),
      count = sorted.length;
    return {
      ...group,
      count,
      median: sorted[Math.floor(count / 2)],
      p95: sorted[Math.ceil(count * 0.95) - 1],
      maximum: sorted[count - 1],
      zeroCount: sorted.filter((v) => v === 0).length,
      scope: "Local worker wall intervals only; not exclusive CPU",
    };
  });
  return {
    ruleId: input.ruleId,
    ui,
    worker,
    records,
    coldOriginal: { ui: samples[0], worker: samples[20] },
    stageSummaries,
    allWorkerIntervals: groups.map(({ events: _, ...g }) => {
      void _;
      return g;
    }),
    wallStageAttributionAllowed: true,
    cpuAttributionAllowed: false,
    coldCPU: "UNQUALIFIED",
    clockScope:
      "Each duration is local to its own event realm; no cross-clock subtraction or exclusive residual",
  };
}
export function analyzeWallCampaign(inputs: SavedRule[]) {
  const ids = Array.from(
    { length: 14 },
    (_, i) => `g36.szvav.fc${String(i + 2).padStart(2, "0")}`,
  );
  assert.deepEqual(
    inputs.map((i) => i.ruleId),
    ids,
    "Exact14 original rules in order required",
  );
  const rules = inputs.map((input) => {
    try {
      return { status: "PASS" as const, analysis: analyzeWallRule(input) };
    } catch (error) {
      return {
        status: "HOLD" as const,
        ruleId: input.ruleId,
        error: String(error),
        rawSamples: input.samples,
      };
    }
  });
  return {
    status: rules.every((r) => r.status === "PASS") ? "PASS" : "HOLD",
    rules,
    retainedSamples: inputs.reduce((n, r) => n + r.samples.length, 0),
    cpuAttributionAllowed: false,
    acceptanceClaim: false,
    scope:
      "Instrumented wall-stage diagnostic; original budget outcomes retained",
  };
}
