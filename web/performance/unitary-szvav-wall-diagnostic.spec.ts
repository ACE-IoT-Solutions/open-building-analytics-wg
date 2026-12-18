/** Diagnostic only: original14/2k/630 endpoint, before any attribution complete capture is required. */
import { expect, test } from "@playwright/test";
import assert from "node:assert/strict";
import {
  appendFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  statfsSync,
  writeFileSync,
} from "node:fs";
import { createHash } from "node:crypto";
import { gzipSync } from "node:zlib";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { index, fixture } from "./szvav/fixtures";
import { installObserver } from "./szvav/observer";
import { measureUI } from "./szvav/ui";
import { measureWorker } from "./szvav/worker";
import { summarize } from "./szvav/stats";
import type { Sample } from "./szvav/types";
import {
  observeDiagnosticWorker,
  diagnosticTransport,
  terminateAfterCapture,
} from "./szvav-diagnostic/transport";
import { InspectorCapture } from "./szvav-diagnostic/capture";
import {
  assertWallCaptureScope,
  wallStageCredit,
} from "./szvav-diagnostic/wall-contract";
import {
  assertCapacity,
  COHORT_INDEX,
  expectedSuccessContracts,
} from "./szvav-diagnostic/plan";
import { checkSourcePins } from "./szvav-diagnostic/source-pins";
import { validateBoundCapture } from "./szvav-diagnostic/prefix";
import type { Call } from "./szvav-diagnostic/prefix";
import type { Event } from "./szvav-diagnostic/events";
interface MainCapture {
  instances: string[];
  phases: { instanceId: string; phase: string }[];
  calls: Call[];
  events: Event[];
  errors: string[];
  overflow: number;
}
assertCapacity();
checkSourcePins(process.env.SZVAV_DIAGNOSTIC_SOURCE_ROOT!);
checkSourcePins(fileURLToPath(new URL("../../", import.meta.url)));
assert.equal(freezeIndex(), COHORT_INDEX);
function freezeIndex() {
  return JSON.parse(readFileSync(process.env.SZVAV_PROFILE_FREEZE!, "utf8"))
    .cohortIndexSha256;
}
const out = process.env.SZVAV_PROFILE_OUT!;
const freeze = JSON.parse(
  readFileSync(process.env.SZVAV_PROFILE_FREEZE!, "utf8"),
);
assert.equal(freeze.wasmSha256, process.env.SZVAV_DIAGNOSTIC_WASM_SHA);
assert.ok(/^[0-9a-f]{64}$/.test(freeze.wasmSha256));
assert.equal(process.env.SZVAV_PROFILE_GO, "FIRST_SZVAV_WALL_630");
assert.ok(
  existsSync(join(out, "CAMPAIGN_STARTED.json")),
  "Exclusive first-run wrapper required",
);
for (const rule of index.rules)
  test(`${rule.ruleId} FIRST coldUI20/full200x2 and worker25 true2k`, async ({
    page,
    browser,
    context,
  }, info) => {
    const disk = statfsSync(out);
    assert.ok(
      disk.bavail * disk.bsize >= 3 * 1024 ** 3,
      "Stage paused below 3GiB; no timing below2GiB",
    );
    const folder = join(out, rule.ruleId);
    mkdirSync(folder, { recursive: false });
    const samplesPath = join(folder, "samples.jsonl");
    writeFileSync(samplesPath, "", { flag: "wx" });
    const uiFixtures = rule.ui.map((item) => fixture(rule, item)),
      workerFixtures = rule.worker.map((item) => fixture(rule, item));
    await page.exposeFunction("__retainSZVAVSample", (record: Sample) =>
      appendFileSync(samplesPath, JSON.stringify(record) + "\n"),
    );
    await page.addInitScript(installObserver);
    observeDiagnosticWorker(page);
    const capture = await InspectorCapture.start(
      browser,
      context,
      page,
      folder,
      "wall",
    );
    try {
      await page.goto("./#rules/" + rule.ruleId);
      await page
        .getByRole("radio", { name: "Derived raw profile v1", exact: true })
        .check();
      await expect(
        page.getByLabel("Original SZVAV request JSON", { exact: true }),
      ).toHaveValue("");
      await expect(
        page.getByRole("region", {
          name: "Complete native SZVAV result",
          exact: true,
        }),
      ).toHaveCount(0);
      await page.evaluate(() => {
        const state = (
          window as unknown as {
            __obaSzvavMainDiagnostic: { instances: string[]; phase: string };
          }
        ).__obaSzvavMainDiagnostic;
        if (state.instances.length)
          throw Error("Unexpected pre-seeded worker before first cold UI");
        state.phase = "ui";
      });
      const uiSamples = await page.evaluate(
        measureUI,
        uiFixtures.map(({ sample, requestJson, presentation }) => ({
          sample,
          requestJson,
          presentation,
        })),
      );
      const proofErrors: string[] = [];
      // Actual user download path, after every UI timer has ended, with no extra evaluation.
      const downloads: import("@playwright/test").Download[] = [];
      page.on("download", (d) => downloads.push(d));
      try {
        await page
          .getByRole("button", {
            name: "Download original request and exact native response",
            exact: true,
          })
          .click({ timeout: 10000 });
        await expect.poll(() => downloads.length, { timeout: 10000 }).toBe(2);
        for (const download of downloads) {
          const body = readFileSync((await download.path())!, "utf8");
          const request = download
            .suggestedFilename()
            .includes("original-request");
          writeFileSync(
            join(
              folder,
              request
                ? "ui-original-request.json.gz"
                : "ui-complete-native.json.gz",
            ),
            gzipSync(body),
          );
          if (request) assert.equal(body, uiFixtures[19].requestJson);
          else assert.deepEqual(JSON.parse(body), uiFixtures[19].expected);
        }
      } catch (e) {
        proofErrors.push("ui-full-export:" + String(e));
      }
      await page.evaluate(() => {
        (
          window as unknown as { __obaSzvavMainDiagnostic: { phase: string } }
        ).__obaSzvavMainDiagnostic.phase = "protocol";
      });
      const workerResult = await diagnosticTransport(
        page,
        measureWorker,
        workerFixtures.map(({ sample, ruleId, requestJson, presentation }) => ({
          sample,
          ruleId,
          requestJson,
          presentation,
        })),
      );
      try {
        assert.ok(
          workerResult.full,
          workerResult.exportError ?? "No complete native export",
        );
        assert.equal(
          workerResult.full.requestJson,
          workerFixtures[24].requestJson,
        );
        assert.deepEqual(
          JSON.parse(workerResult.full.resultJson),
          workerFixtures[24].expected,
        );
        writeFileSync(
          join(folder, "worker-original-request.json.gz"),
          gzipSync(workerResult.full.requestJson),
        );
        writeFileSync(
          join(folder, "worker-complete-native.json.gz"),
          gzipSync(workerResult.full.resultJson),
        );
      } catch (e) {
        proofErrors.push("worker-full-export:" + String(e));
      }
      const inspected = await capture.finish();
      const main = await page.evaluate(
        () =>
          (window as unknown as { __obaSzvavMainDiagnostic: MainCapture })
            .__obaSzvavMainDiagnostic,
      );
      try {
        const contracts = expectedSuccessContracts(main.calls, main.phases);
        assert.equal(
          inspected.errors.length,
          0,
          JSON.stringify(inspected.errors),
        );
        assertWallCaptureScope(inspected);
        assert.ok(
          inspected.targets.every((t) => t.metadata),
          "Complete worker metadata required",
        );
        validateBoundCapture(
          main,
          inspected.targets.map((t) => ({
            instanceId: t.metadata!.instanceId,
            targetId: t.targetId,
            capture: t.metadata!,
          })),
          2,
          contracts,
        );
        writeFileSync(
          join(folder, "validated-identity-contract.json"),
          JSON.stringify(
            {
              main,
              contracts,
              status:
                "complete prefix/stages before WALL attribution; CPU attribution unqualified; no private Rust stages inferred",
            },
            null,
            2,
          ),
        );
      } catch (error) {
        proofErrors.push("capture-integrity:" + String(error));
      }
      await terminateAfterCapture(page);
      const ledger = await page.evaluate(() => window.__szvavProfileLedger);
      const evaluations = ledger.calls.filter((c) => c.type === "evaluate");
      const expectedRequests = [...uiFixtures, ...workerFixtures].map(
        (c) => c.requestJson,
      );
      try {
        assert.equal(ledger.workers, 2);
        assert.equal(evaluations.length, 45);
        assert.equal(ledger.snapshots.length, 45);
        assert.deepEqual(
          evaluations.map((c) => c.requestJson),
          expectedRequests,
        );
        assert.equal(new Set(ledger.snapshots.map((s) => s.token)).size, 45);
        assert.ok(
          ledger.snapshots.every(
            (s) => s.rowCount === 2000 && s.segmentCount === 1999,
          ),
        );
        assert.equal(ledger.calls.filter((c) => c.type === "boot").length, 1);
        assert.equal(ledger.calls.filter((c) => c.type === "export").length, 2);
        assert.equal(ledger.errors.length, 0);
      } catch (e) {
        proofErrors.push("observed-call-custody:" + String(e));
      }
      const requestHashes = evaluations.map((c) =>
        createHash("sha256")
          .update(c.requestJson ?? "")
          .digest("hex"),
      );
      const ui = summarize(uiSamples, 20, 16.7),
        worker = summarize(workerResult.samples, 25, 5);
      const result = {
        ruleId: rule.ruleId,
        recipe: rule.recipe,
        diagnosticOnly: true,
        coldCPU: inspected.targets.map((t) => t.coldCPU),
        wallStageAttributionAllowed: wallStageCredit(
          proofErrors,
          ui.allComplete,
          worker.allComplete,
          workerResult.bootError,
          workerResult.exportError,
        ),
        cpuAttributionAllowed: false,
        privateRustStagesObserved: false,
        ui,
        worker,
        proofErrors,
        workerBootError: workerResult.bootError,
        workerExportError: workerResult.exportError,
        observed: {
          workers: ledger.workers,
          evaluateRPCs: evaluations.length,
          snapshots: ledger.snapshots,
          errors: ledger.errors,
          calls: ledger.calls.map(({ requestJson, ...rest }) => ({
            ...rest,
            ...(requestJson
              ? {
                  requestSha256: createHash("sha256")
                    .update(requestJson)
                    .digest("hex"),
                }
              : {}),
          })),
          requestHashes,
        },
        sourceProvenNativeMapping: {
          ownerEvaluationsPerCompletedEvaluateRPC: 1,
          snapshotsPerCompletedEvaluateRPC: 1,
          dynamicNativeFunctionCounter: false,
        },
        coldScope:
          "UI first includes worker init; worker first scientific eval after separate readiness; no seed/warmups",
        budgetsUnchanged: true,
      };
      const path = join(folder, "first-result.json");
      writeFileSync(path, JSON.stringify(result, null, 2));
      await info.attach("first-result", {
        path,
        contentType: "application/json",
      });
      expect(proofErrors).toEqual([]);
      expect(ui.allComplete).toBe(true);
      expect(worker.allComplete).toBe(true);
      // Limits remain5/16.7 in summarize above. Instrumented data is diagnostic,
      // never formal acceptance or overhead-subtracted shipping timing.
    } finally {
      try {
        await capture.finish();
      } finally {
        await terminateAfterCapture(page);
      }
    }
  });
