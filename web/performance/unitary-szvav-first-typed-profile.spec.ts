/** FIRST typed-owner630 only; actual cold UI then separate boot-ready worker, all data retained. */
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
import { index, fixture } from "./szvav/fixtures";
import { installObserver } from "./szvav/observer";
import { measureUI } from "./szvav/ui";
import { measureWorker } from "./szvav/worker";
import { summarize } from "./szvav/stats";
import type { Sample } from "./szvav/types";
import {
  observeUnitarySZVAVWorker,
  unitarySZVAVTransport,
} from "../browser/unitary-szvav-preview-client";
const out = process.env.SZVAV_PROFILE_OUT!;
const freeze = JSON.parse(
  readFileSync(process.env.SZVAV_PROFILE_FREEZE!, "utf8"),
);
assert.match(freeze.wasmSha256, /^[0-9a-f]{64}$/);
assert.equal(
  freeze.cohortIndexSha256,
  "c5e88503d698dbdf3c069d355c8763d7fba1f47b5418ab8b67c179f1ec281fe5",
);
assert.equal(process.env.SZVAV_PROFILE_GO, "FIRST_TYPED630");
assert.ok(
  existsSync(join(out, "CAMPAIGN_STARTED.json")),
  "Exclusive first-run wrapper required",
);
for (const rule of index.rules)
  test(`${rule.ruleId} FIRST coldUI20/full200x2 and worker25 true2k`, async ({
    page,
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
    observeUnitarySZVAVWorker(page);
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
    const workerResult = await unitarySZVAVTransport(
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
    expect(ui.p95).toBeLessThan(16.7);
    expect(worker.p95).toBeLessThan(5);
  });
