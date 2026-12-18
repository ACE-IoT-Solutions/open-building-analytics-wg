import { expect, test } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import {
  observeScheduleRuntimeWorker,
  scheduleRuntimeTransport,
} from "./schedule-runtime-preview-client";
import { scheduleCohort, scheduleIds } from "./schedule-runtime-fixtures";
// The authority decoder reads pinned original PostgreSQL observations and hand refusals.
// No native evaluator, pandas or expected answer synthesis is involved.
const canonical = JSON.parse(
  execFileSync(
    "uv",
    [
      "run",
      "python",
      "-c",
      `
import json
from pathlib import Path
from conformance.schedule_runtime import decode_case,SLUGS
root=Path.cwd()
print(json.dumps([dict(ruleId='openfdd.'+slug,**decode_case(p,'openfdd.'+slug,root=root))
for slug in SLUGS for p in sorted((root/'rules/openfdd'/slug/'vectors').glob('*/request.json'))]))
`,
    ],
    { cwd: new URL("../../", import.meta.url), maxBuffer: 64 * 1024 * 1024 },
  ).toString(),
) as {
  ruleId: string;
  id: string;
  request: string;
  expected: Record<string, unknown>;
}[];
const zeroHexControls = JSON.parse(
  readFileSync(
    new URL(
      "../../docs/evidence/schedule-zero-hex-rust-repair-20261218/_generated/browser-controls.json",
      import.meta.url,
    ),
    "utf8",
  ),
) as {
  cases: {
    id: string;
    requestJson: string;
    expected: Record<string, unknown>;
  }[];
};
test.beforeEach(({ page }) => observeScheduleRuntimeWorker(page));
for (const row of zeroHexControls.cases)
  test(`zero-hex ${row.id}: editor to worker to full native export`, async ({
    page,
  }, testInfo) => {
    await page.goto("./#rules/openfdd.sched-1");
    await page
      .getByLabel("Complete source request, including parameters")
      .fill(row.requestJson);
    await page
      .getByRole("button", { name: "Evaluate in native WASM", exact: true })
      .click();
    const view = page.getByRole("region", {
      name: "Native schedule runtime result",
      exact: true,
    });
    await expect(view).toBeVisible();
    const downloads: import("@playwright/test").Download[] = [];
    page.on("download", (download) => downloads.push(download));
    await view
      .getByRole("button", {
        name: "Export exact full request and native response",
      })
      .click();
    await expect.poll(() => downloads.length).toBe(2);
    for (const download of downloads) {
      const path = testInfo.outputPath(download.suggestedFilename());
      await download.saveAs(path);
      // Preserve the literal exported result before parsing or comparison.
      const actual = readFileSync(path, "utf8");
      if (download.suggestedFilename().includes("requestJson"))
        expect(actual).toBe(row.requestJson);
      else expect(JSON.parse(actual)).toEqual(row.expected);
    }
  });
test("525 source outcomes: complete success responses and typed refusal kind/path", async ({
  page,
}) => {
  test.setTimeout(180000);
  await page.goto("./#rules/openfdd.sched-1");
  await page
    .getByLabel("Complete source request, including parameters")
    .fill(JSON.stringify(scheduleCohort("sched-1", 2000).request));
  await page
    .getByRole("button", { name: "Evaluate in native WASM", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Native schedule runtime result",
      exact: true,
    }),
  ).toBeVisible();
  const failures = await scheduleRuntimeTransport(
    page,
    async (Engine, cases) => {
      const engine = new Engine();
      const failures = [];
      const equal = (a: unknown, b: unknown): boolean => {
        if (typeof a === "number" && typeof b === "number")
          return Object.is(a, b);
        if (
          a === null ||
          b === null ||
          typeof a !== "object" ||
          typeof b !== "object"
        )
          return a === b;
        const left = a as Record<string, unknown>,
          right = b as Record<string, unknown>;
        return (
          Object.keys(left).length === Object.keys(right).length &&
          Object.keys(left).every((k) => k in right && equal(left[k], right[k]))
        );
      };
      for (const row of cases) {
        try {
          const snapshot = await engine.evaluate(row.ruleId, row.request);
          const full = await engine.export(snapshot.token);
          if (
            full.requestJson !== row.request ||
            !equal(JSON.parse(full.resultJson), row.expected)
          )
            failures.push(row.ruleId + "/" + row.id);
        } catch (error) {
          const expected = row.expected.error as
            { kind: string; path: string } | undefined;
          const actual = error as { code: string; path: string };
          if (
            !expected ||
            actual.code !== expected.kind ||
            actual.path !== expected.path
          )
            failures.push(row.ruleId + "/" + row.id + ":" + String(error));
        }
      }
      engine.close();
      return failures;
    },
    canonical,
  );
  expect(canonical).toHaveLength(525);
  expect(failures).toEqual([]);
});
for (const slug of scheduleIds)
  test(`${slug}100k full export, bounded all-field table and lifecycle`, async ({
    page,
  }) => {
    test.setTimeout(180000);
    const fixture = scheduleCohort(slug, 100000);
    const text = JSON.stringify(fixture.request);
    await page.goto("./#rules/" + fixture.ruleId);
    await page
      .getByLabel("Complete source request, including parameters")
      .fill(JSON.stringify(scheduleCohort(slug, 2000).request));
    await page
      .getByRole("button", { name: "Evaluate in native WASM", exact: true })
      .click();
    await expect(
      page
        .getByRole("region", {
          name: "Native schedule runtime result",
          exact: true,
        })
        .locator("tbody tr"),
    ).toHaveCount(200);
    // Caller-data network observation begins after static worker/WASM startup.
    const outbound: string[] = [];
    page.on("request", (request) => {
      if (!/^(blob|data):/.test(request.url())) outbound.push(request.url());
    });
    await page.getByLabel("Local source JSON", { exact: true }).setInputFiles({
      name: "hand100k.json",
      mimeType: "application/json",
      buffer: Buffer.from(text),
    });
    await page
      .getByRole("button", { name: "Evaluate in native WASM", exact: true })
      .click();
    const view = page.getByRole("region", {
      name: "Native schedule runtime result",
      exact: true,
    });
    await expect(view.locator("tbody tr")).toHaveCount(200, { timeout: 60000 });
    expect(
      (await view.locator("thead th").allTextContents())
        .map((x) => x.trim())
        .sort(),
    ).toEqual(Object.keys(fixture.expected.trace).sort());
    // Every original row remains reachable through the actual application pagination.
    for (let offset = 200; offset < 100000; offset += 200) {
      await view
        .getByRole("button", { name: "Next rows", exact: true })
        .click();
      await expect(
        view
          .locator("tbody tr")
          .first()
          .locator("td")
          .nth(
            (await view.locator("thead th").allTextContents()).findIndex(
              (field) => field.trim() === "timestampUtc",
            ),
          ),
      ).toHaveText(JSON.stringify(fixture.request.timestampsUtc[offset]));
      await expect(view.locator("tbody tr")).toHaveCount(200);
    }
    const fields = (await view.locator("thead th").allTextContents()).map((x) =>
      x.trim(),
    );
    const trace = fixture.expected.trace as Record<string, unknown[]>;
    await expect(view.locator("tbody tr").last().locator("td")).toHaveText(
      fields.map((field) => JSON.stringify(trace[field][99999])),
    );
    const downloads: import("@playwright/test").Download[] = [];
    page.on("download", (value) => downloads.push(value));
    await view
      .getByRole("button", {
        name: "Export exact full request and native response",
      })
      .click();
    await expect.poll(() => downloads.length).toBe(2);
    for (const download of downloads) {
      const actual = readFileSync((await download.path())!, "utf8");
      if (download.suggestedFilename().includes("requestJson"))
        expect(actual).toBe(text);
      else {
        const response = JSON.parse(actual);
        expect(response.summary).toEqual(fixture.expected.summary);
        expect(response.trace).toEqual(fixture.expected.trace);
      }
    }
    await page
      .getByRole("button", { name: "Clear local data", exact: true })
      .click();
    await expect(view).toHaveCount(0);
    await expect(
      page.getByLabel("Complete source request, including parameters"),
    ).toHaveValue("");
    expect(outbound).toEqual([]);
  });
