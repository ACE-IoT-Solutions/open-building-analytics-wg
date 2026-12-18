import test from "node:test";
import assert from "node:assert/strict";
import {
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  symlinkSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { analysisFixture } from "./szvav-diagnostic-analysis-fixture";
import {
  analyzeWallRule,
  analyzeWallCampaign,
} from "../performance/szvav-diagnostic/wall-analysis";
import { writeSavedWallAnalysis } from "../performance/szvav-diagnostic/wall-analysis-io";
test("complete metadata retains ALL attempts and failed original budgets, two separate parse occurrences", () => {
  const r = analyzeWallRule(analysisFixture());
  assert.equal(r.records.length, 45);
  assert.equal(r.ui.pass, false);
  assert.equal(r.worker.pass, false);
  assert.equal(r.cpuAttributionAllowed, false);
  assert.equal(r.wallStageAttributionAllowed, true);
  assert.deepEqual(
    r.records[0].workerIntervals
      .filter((i) => i.stage === "json-parse")
      .map((i) => i.occurrence),
    [1, 2],
  );
  assert.equal(r.records[0].mainEvaluateRoundTripMs, 200);
  assert.equal(
    r.stageSummaries.find(
      (s) =>
        s.phase === "ui" &&
        s.command === "evaluate" &&
        s.stage === "evaluate-owned",
    )!.count,
    20,
  );
  assert.equal(
    r.stageSummaries.find(
      (s) =>
        s.phase === "protocol" &&
        s.command === "evaluate" &&
        s.stage === "evaluate-owned",
    )!.count,
    25,
  );
  assert.deepEqual(
    r.stageSummaries
      .filter(
        (s) =>
          s.phase === "ui" &&
          s.command === "evaluate" &&
          s.stage === "json-parse",
      )
      .map((s) => s.count),
    [20, 20],
  );
  assert.ok(
    r.allWorkerIntervals.some((g) =>
      g.intervals.some((i) => i.stage === "export-json"),
    ),
  );
});
for (const mutation of [
  "missing-sample",
  "duplicate-sample",
  "wrong-request",
  "wrong-snapshot-token",
  "missing-export-proof",
  "removed-whole-pair",
  "missing-main-triple",
  "wrong-target",
  "CPU-credit",
  "private-stage",
  "negative-clock",
  "reordered-global-calls",
])
  test("saved stage integrity HOLD: " + mutation, () => {
    const f = analysisFixture();
    if (mutation === "missing-sample") f.samples.pop();
    if (mutation === "duplicate-sample") f.samples[1].sample = 1;
    if (mutation === "wrong-request")
      f.result.observed.calls.find(
        (c) => c.type === "evaluate",
      )!.requestSha256 = "bad";
    if (mutation === "wrong-snapshot-token")
      f.result.observed.snapshots[0].token = "foreign";
    if (mutation === "missing-export-proof") f.exportsVerified.worker = false;
    if (mutation === "removed-whole-pair") {
      const capture = f.capture.targets[0].metadata;
      capture.events = capture.events.filter(
        (e) => !(e.rpcId === 1 && e.stage.startsWith("evaluate-owned:")),
      );
      capture.events.forEach((e, i) => (e.sequence = i + 1));
    }
    if (mutation === "missing-main-triple") {
      f.main.events.splice(0, 1);
      f.main.events.forEach((e, i) => (e.sequence = i + 1));
    }
    if (mutation === "wrong-target") f.capture.targets[0].targetId = "foreign";
    if (mutation === "CPU-credit") f.capture.cpuAttributionAllowed = true;
    if (mutation === "private-stage") f.result.privateRustStagesObserved = true;
    if (mutation === "negative-clock")
      f.capture.targets[0].metadata.events[8].now = -1;
    if (mutation === "reordered-global-calls") f.main.calls.reverse();
    assert.throws(() => analyzeWallRule(f));
  });
test("independent clock-origin translation changes NO intervals or joins", () => {
  const first = analysisFixture(),
    second = structuredClone(first);
  second.capture.targets[0].metadata.events.forEach((e) => (e.now += 1e9));
  second.capture.targets[1].metadata.events.forEach((e) => (e.now -= 1e6));
  second.main.events.forEach((e) => (e.now += 5e8));
  assert.deepEqual(analyzeWallRule(first), analyzeWallRule(second));
});
test("14-rule630 exact campaign retains every rule even one HOLD", () => {
  const inputs = Array.from({ length: 14 }, (_, i) => {
    const f = analysisFixture();
    f.ruleId = `g36.szvav.fc${String(i + 2).padStart(2, "0")}`;
    f.result.ruleId = f.ruleId;
    return f;
  });
  let report = analyzeWallCampaign(inputs);
  assert.equal(report.status, "PASS");
  assert.equal(report.retainedSamples, 630);
  inputs[2].exportsVerified.ui = false;
  report = analyzeWallCampaign(inputs);
  assert.equal(report.status, "HOLD");
  assert.equal(report.rules.length, 14);
  assert.equal(report.retainedSamples, 630);
  assert.throws(() => analyzeWallCampaign(inputs.slice(1)));
});
test("missing saved custody writes explicit HOLD with ALL14 raw paths; output never overwritten", () => {
  const dir = mkdtempSync(join(tmpdir(), "oba-wall-offline-test-"));
  try {
    const output = join(dir, "hold.json");
    assert.throws(
      () =>
        writeSavedWallAnalysis(
          dir,
          join(dir, "cohorts"),
          output,
          "a".repeat(64),
        ),
      /outside immutable inputs/,
    );
    assert.equal(
      writeSavedWallAnalysis(
        join(dir, "missing-campaign"),
        join(dir, "missing-cohorts"),
        output,
        "a".repeat(64),
      ),
      "HOLD",
    );
    const report = JSON.parse(readFileSync(output, "utf8"));
    assert.equal(report.rawSamples.length, 14);
    assert.equal(report.acceptanceClaim, false);
    assert.throws(() =>
      writeSavedWallAnalysis(
        join(dir, "missing-campaign"),
        join(dir, "missing-cohorts"),
        output,
        "a".repeat(64),
      ),
    );
  } finally {
    rmSync(dir, { recursive: true });
  }
});
test("output cannot enter frozen inputs through existing directory aliases", () => {
  const dir = mkdtempSync(join(tmpdir(), "oba-wall-alias-test-"));
  try {
    const frozen = join(dir, "frozen"),
      alias = join(dir, "alias"),
      other = join(dir, "other");
    mkdirSync(frozen);
    symlinkSync(frozen, alias, "dir");
    for (const [campaign, cohorts, output] of [
      [frozen, other, join(alias, "analysis.json")],
      [other, frozen, join(alias, "analysis.json")],
      [alias, other, join(frozen, "analysis.json")],
    ])
      assert.throws(
        () => writeSavedWallAnalysis(campaign, cohorts, output, "a".repeat(64)),
        /outside immutable inputs/,
      );
    assert.deepEqual(readdirSync(frozen), []);
  } finally {
    rmSync(dir, { recursive: true });
  }
});
