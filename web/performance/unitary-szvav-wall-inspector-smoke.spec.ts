/** One non-timing real-inspector case; no sample loops, stats or630 imports. */
import { expect, test } from "@playwright/test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { serialize } from "node:v8";
import { szvavCases } from "../browser/unitary-szvav-native-fixtures";
import { InspectorCapture } from "./szvav-diagnostic/capture";
import { assertWallCaptureScope } from "./szvav-diagnostic/wall-contract";
import { validateBoundCapture, type Call } from "./szvav-diagnostic/prefix";
import type { Event } from "./szvav-diagnostic/events";
import {
  smokePresentation,
  smokeDisplay,
} from "./szvav-diagnostic/smoke-projection";
assert.equal(
  process.env.SZDIAG_SMOKE_GO,
  "FIRST_NON_TIMING_WALL_INSPECTOR_SMOKE",
);
assert.equal(
  createHash("sha256")
    .update(readFileSync(process.env.SZVAV_INPUTS!))
    .digest("hex"),
  process.env.SZDIAG_SMOKE_INPUT_SHA256,
);
const witnesses = szvavCases.filter((c) => c.id === "fc02-healthy");
assert.equal(witnesses.length, 1);
const witness = witnesses[0],
  expected = smokePresentation(witness.expected);
interface Main {
  instances: string[];
  calls: Call[];
  events: Event[];
  errors: string[];
  overflow: number;
}
test("one original healthy empty-UI Evaluate has complete real inspector identity and cleanup", async ({
  browser,
  context,
  page,
}) => {
  const out = process.env.SZDIAG_SMOKE_OUT!;
  mkdirSync(out, { recursive: false });
  writeFileSync(
    join(out, "witness.json"),
    JSON.stringify(
      {
        id: witness.id,
        ruleId: witness.ruleId,
        inputFileSha256: process.env.SZDIAG_SMOKE_INPUT_SHA256,
        requestSha256: createHash("sha256")
          .update(witness.request)
          .digest("hex"),
        scope:
          "existing independent expected envelope; one UI Evaluate, no export/window/seed/stats",
      },
      null,
      2,
    ),
  );
  const replies: {
    id: number;
    result?: Record<string, unknown>;
    error?: unknown;
  }[] = [];
  await page.exposeFunction(
    "__retainSZDiagSmokeReply",
    (reply: (typeof replies)[number]) => {
      if (replies.length >= 2) throw Error("Unexpected repeated smoke replies");
      replies.push(reply);
      writeFileSync(join(out, "actual-replies.v8"), serialize(replies));
      writeFileSync(
        join(out, "actual-replies-readable.json"),
        JSON.stringify(replies, null, 2),
      );
    },
  );
  // Passive bounded test observer only; no app API or worker-function replacement.
  await page.addInitScript(() => {
    const Original = window.Worker;
    window.Worker = class extends Original {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        if (/unitarySZVAV\.worker/.test(String(url)))
          this.addEventListener("message", (event) => {
            void (
              window as unknown as {
                __retainSZDiagSmokeReply: (reply: unknown) => Promise<void>;
              }
            ).__retainSZDiagSmokeReply(event.data);
          });
      }
    };
  });
  const capture = await InspectorCapture.start(
    browser,
    context,
    page,
    out,
    "wall",
  );
  try {
    await page.goto("./#rules/" + witness.ruleId);
    await page
      .getByRole("radio", { name: "Derived raw profile v1", exact: true })
      .check();
    const input = page.getByLabel("Original SZVAV request JSON", {
      exact: true,
    });
    await expect(input).toHaveValue("");
    await expect(
      page.getByRole("region", {
        name: "Complete native SZVAV result",
        exact: true,
      }),
    ).toHaveCount(0);
    await page.evaluate(() => {
      const state = (
        window as unknown as {
          __obaSzvavMainDiagnostic: Main & { phase: string };
        }
      ).__obaSzvavMainDiagnostic;
      if (state.instances.length || state.calls.length)
        throw Error("Unexpected pre-seeded worker/RPC");
      state.phase = "smoke";
    });
    await input.fill(witness.request);
    await page
      .getByRole("button", { name: "Evaluate native SZVAV", exact: true })
      .click();
    const region = page.getByRole("region", {
      name: "Complete native SZVAV result",
      exact: true,
    });
    await expect(region).toBeVisible();
    await expect.poll(() => replies.length).toBe(1);
    assert.equal(replies[0].id, 1);
    assert.equal(replies[0].error, undefined);
    const { token, ...body } = replies[0].result!;
    assert.equal(typeof token, "string");
    assert.ok(token);
    assert.deepEqual(body, expected);
    await expect(region).toHaveAttribute("data-token", token as string);
    for (const [label, fields, rows] of [
      ["Native observation rows", expected.rowFields, expected.rows.rows],
      ["Native held segments", expected.segmentFields, expected.segments.rows],
    ] as const) {
      const section = region.getByRole("region", { name: label, exact: true });
      await expect(section.locator("thead th")).toHaveText([
        "Native index",
        ...fields,
      ]);
      await expect(section.locator("tbody tr")).toHaveCount(rows.length);
      for (let i = 0; i < rows.length; i++)
        await expect(
          section.locator("tbody tr").nth(i).locator("td"),
        ).toHaveText([
          String(i),
          ...fields.map((k) => smokeDisplay(rows[i][k])),
        ]);
    }
    const inspected = await capture.finish();
    const main = await page.evaluate(
      () =>
        (window as unknown as { __obaSzvavMainDiagnostic: Main })
          .__obaSzvavMainDiagnostic,
    );
    writeFileSync(join(out, "main.json"), JSON.stringify(main, null, 2));
    assert.equal(main.instances.length, 1);
    const contracts = [
      {
        instanceId: main.instances[0],
        id: 1,
        type: "evaluate",
        outcome: "success" as const,
      },
    ];
    assert.equal(inspected.errors.length, 0, JSON.stringify(inspected.errors));
    assert.equal(inspected.targets.length, 1);
    const target = inspected.targets[0];
    assert.ok(target.metadata);
    assertWallCaptureScope(inspected);
    const stops = inspected.protocol.filter(
      (event) => (event as { stage: string }).stage === "profiler-stop-ack",
    ) as { quiescenceReached: boolean; targetId: string }[];
    assert.deepEqual(
      stops.map((stop) => [stop.targetId, stop.quiescenceReached]),
      [[target.targetId, true]],
    );
    validateBoundCapture(
      main,
      [
        {
          instanceId: target.metadata.instanceId,
          targetId: target.targetId,
          capture: target.metadata,
        },
      ],
      1,
      contracts,
    );
    writeFileSync(
      join(out, "receipt.json"),
      JSON.stringify(
        {
          status: "PASS",
          contracts,
          targetId: target.targetId,
          coldCPU: target.coldCPU,
          stopAcknowledgements: stops,
          privateRustStagesObserved: false,
          wallStageAttributionAllowed: true,
          cpuAttributionAllowed: false,
          noTimingStatistics: true,
          no630Seed: true,
          snapshotAllFieldsEqualIndependentWitness: true,
        },
        null,
        2,
      ),
    );
  } finally {
    try {
      const main = await page.evaluate(
        () =>
          (window as unknown as { __obaSzvavMainDiagnostic: Main })
            .__obaSzvavMainDiagnostic,
      );
      writeFileSync(join(out, "main.json"), JSON.stringify(main, null, 2));
    } catch (error) {
      writeFileSync(
        join(out, "main-read-error.json"),
        JSON.stringify({ error: String(error) }),
      );
    } finally {
      await capture.finish();
    }
  }
});
