/** Saved-only: never connects to browser/native; never invents missing main capture. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { deserialize } from "node:v8";
import type { Capture } from "./events";
import { UUID } from "./events";
import { validateInstrumentedStages } from "./prefix";
import { validateRequiredStages } from "./required-stages";
import { smokePresentation } from "./smoke-projection";
import type { NativeResponse } from "../../browser/unitary-szvav-native-fixtures";
const [folder, inputs, output] = process.argv.slice(2);
assert.ok(
  folder && inputs && output,
  "saved folder/input253/output receipt required",
);
assert.equal(existsSync(output), false, "new independent offline receipt only");
const bytes = readFileSync(join(folder, "capture.json"));
const saved = JSON.parse(bytes.toString()) as {
  errors: string[];
  protocol: { stage: string; targetId: string; quiescenceReached?: boolean }[];
  targets: {
    targetId: string;
    waiting: boolean;
    profilerStarted: boolean;
    profilerToken: string;
    metadata: Capture & { profilerTokenAtPrelude: string | null };
    coldCPU: { status: string; scope: string };
  }[];
};
assert.deepEqual(saved.errors, []);
assert.equal(saved.targets.length, 1);
const target = saved.targets[0],
  capture = target.metadata;
assert.ok(UUID.test(capture.instanceId));
assert.equal(capture.overflow, 0);
assert.deepEqual(capture.errors, []);
assert.equal(capture.events[0].stage, "prelude-installed");
assert.equal(
  capture.events.filter((e) => e.stage === "prelude-installed").length,
  1,
);
assert.equal(
  capture.events.filter((e) => e.stage === "handler-registered").length,
  1,
);
for (const [i, event] of capture.events.entries()) {
  assert.equal(event.sequence, i + 1);
  assert.equal(event.instanceId, capture.instanceId);
}
const entries = capture.events.filter((e) => e.stage === "handler-entry");
assert.equal(entries.length, 1);
assert.equal(entries[0].rpcId, 1);
assert.equal(entries[0].command, "evaluate");
const contract = [
  {
    instanceId: capture.instanceId,
    id: 1,
    type: "evaluate",
    outcome: "success" as const,
  },
];
validateInstrumentedStages(capture);
validateRequiredStages(capture, contract);
const stops = saved.protocol.filter((e) => e.stage === "profiler-stop-ack");
assert.equal(stops.length, 1);
assert.equal(stops[0].targetId, target.targetId);
assert.equal(stops[0].quiescenceReached, true);
const inputBytes = readFileSync(inputs),
  cases = JSON.parse(inputBytes.toString()) as {
    id: string;
    expected: NativeResponse;
  }[];
const witnesses = cases.filter((c) => c.id === "fc02-healthy");
assert.equal(witnesses.length, 1);
const rawReplies = readFileSync(join(folder, "actual-replies.v8"));
const replies = deserialize(rawReplies) as {
  id: number;
  result: { token: string };
  error?: unknown;
}[];
assert.equal(replies.length, 1);
assert.equal(replies[0].id, 1);
assert.equal(replies[0].error, undefined);
const { token, ...body } = replies[0].result;
assert.ok(token);
assert.deepEqual(body, smokePresentation(witnesses[0].expected));
const bodyStartCovered =
  target.waiting &&
  target.profilerStarted &&
  target.profilerToken === capture.profilerTokenAtPrelude;
assert.equal(
  target.coldCPU.status,
  bodyStartCovered ? "original-worker-body-covered" : "HOLD",
);
const mainPresent = existsSync(join(folder, "main.json"));
writeFileSync(
  output,
  JSON.stringify(
    {
      scope:
        "saved-only first smoke; no calls/replay or missing-main reconstruction",
      captureSha256: createHash("sha256").update(bytes).digest("hex"),
      inputsSha256: createHash("sha256").update(inputBytes).digest("hex"),
      v8RepliesSha256: createHash("sha256").update(rawReplies).digest("hex"),
      workerLocalStagesAndCleanup: "PASS",
      snapshotAllIndependentFields: "PASS",
      stopQuiescence: true,
      actualConstructorUuidBinding:
        "UNPROVEN: main capture not validated by this saved-only checker",
      mainPresent,
      mainBounds: "UNQUALIFIED",
      bodyStartCovered,
      observedPreludeToken: capture.profilerTokenAtPrelude,
      coldCPU: target.coldCPU,
      processColdCPU: "UNCLAIMED",
      wholeSmokeResult: "HOLD; first DOM-format assertion failure remains",
      targetId: target.targetId,
      workerInstanceId: capture.instanceId,
    },
    null,
    2,
  ) + "\n",
);
