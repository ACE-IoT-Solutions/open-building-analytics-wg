import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
import { fcuCases, fcuIds, type FCUCase } from "./unitary-fcu-fixtures";
import {
  observeUnitaryFCUWorker,
  unitaryFCUTransport,
} from "./unitary-fcu-preview-client";
const positive = process.env.FCU_FIXTURE_KIND === "positive";
const editor = (page: Page) =>
  page.getByLabel("Original FCU request JSON", { exact: true });
const result = (page: Page) =>
  page.getByRole("region", { name: "Complete native FCU result", exact: true });
async function load(page: Page, fixture: FCUCase) {
  await page.goto("./#rules/" + fixture.ruleId);
  await editor(page).fill(fixture.request);
  await page
    .getByRole("button", { name: "Evaluate native FCU", exact: true })
    .click();
  await expect(result(page)).toBeVisible();
}
test.beforeEach(({ page }) => observeUnitaryFCUWorker(page));
if (!positive)
  for (const ruleId of fcuIds)
    test(`${ruleId} actualNIM before worker and payload controls`, async ({
      page,
    }) => {
      const workers: string[] = [];
      page.on("worker", (worker) => {
        if (/unitaryFCU\.worker/.test(worker.url())) workers.push(worker.url());
      });
      await page.goto("./#rules/" + ruleId);
      await expect(
        page.getByRole("region", { name: "FCU native workspace", exact: true }),
      ).toContainText("Native Rust FCU evaluation is unavailable");
      await expect(editor(page)).toHaveCount(0);
      await expect(
        page.getByRole("button", { name: "Evaluate native FCU", exact: true }),
      ).toHaveCount(0);
      expect(workers).toEqual([]);
    });
if (positive) {
  test("physicalfivecard WASM preserves all47 independent complete native responses", async ({
    page,
  }) => {
    await load(page, fcuCases[0]);
    const failures = await unitaryFCUTransport(
      page,
      async (Engine, cases) => {
        const engine = new Engine(),
          failures: string[] = [];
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
            Object.keys(left).every(
              (k) => k in right && equal(left[k], right[k]),
            )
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
              failures.push(row.id);
            for (const section of ["rows", "segments"] as const) {
              const count =
                section === "rows" ? snapshot.rowCount : snapshot.segmentCount;
              for (let index = 0; index < count; index += 200) {
                const view = await engine.read(snapshot.token, section, index);
                if (
                  view.rows.length !== Math.min(200, count - index) ||
                  view.start !== index
                )
                  failures.push(row.id + "/" + section);
              }
            }
          } catch (error) {
            failures.push(row.id + ":" + String(error));
          }
        }
        const snapshot = await engine.evaluate(
          cases[0].ruleId,
          cases[0].request,
        );
        await engine.clear();
        try {
          await engine.export(snapshot.token);
          failures.push("stale export admitted");
        } catch (error) {
          if ((error as { code: string }).code !== "stale_snapshot")
            failures.push("wrong stale refusal");
        }
        for (const id of [
          "g36.fcu.fc99",
          "g36.szvav.fc01",
          "oba.sensor.flatline",
        ]) {
          try {
            await engine.evaluate(id, "{");
            failures.push("unknown/family admitted:" + id);
          } catch (error) {
            const refused = error as { code: string; path: string };
            if (refused.code !== "unknown_rule" || refused.path !== "/ruleId")
              failures.push("wrong availability refusal:" + id);
          }
        }
        for (const [raw, expectedCode, expectedPath] of [
          ["\ud800", "worker_transport", "/requestJson"],
          [
            cases[0].request.replaceAll("FCU-A", "FCU-\\ud800"),
            "request_shape",
            "",
          ],
        ]) {
          try {
            await engine.evaluate(cases[0].ruleId, raw);
            failures.push("malformed Unicode admitted");
          } catch (error) {
            const refused = error as {
              code: string;
              path: string;
              nativeJson?: string;
            };
            if (refused.code !== expectedCode || refused.path !== expectedPath)
              failures.push("wrong Unicode refusal:" + String(error));
            if (expectedCode === "request_shape" && !refused.nativeJson)
              failures.push("escaped Unicode did not reach native");
          }
        }
        engine.close();
        return failures;
      },
      fcuCases,
    );
    expect(fcuCases).toHaveLength(47);
    expect(failures).toEqual([]);
  });
  for (const fixture of fcuCases)
    test(`all fields and exact exports ${fixture.id}`, async ({ page }) => {
      await load(page, fixture);
      const value = fixture.expected as {
        result: {
          raw: unknown[];
          unsuppressedConfirmed: unknown[];
          confirmed: unknown[];
          summary: Record<string, unknown>;
        };
        trace: Record<string, unknown[]> & {
          processedMeans: Record<string, unknown[]>;
          segments: Record<string, unknown>[];
        };
      };
      const observation = result(page).getByRole("region", {
        name: "Native observation rows",
        exact: true,
      });
      const actual = await observation.locator("table").evaluate((table) => {
        const fields = [...table.querySelectorAll("thead th")]
          .map((th) => th.textContent!.trim())
          .slice(1);
        return [...table.querySelectorAll("tbody tr")].map((row) =>
          Object.fromEntries(
            [...row.querySelectorAll("td")]
              .slice(1)
              .map((cell, i) => [fields[i], JSON.parse(cell.textContent!)]),
          ),
        );
      });
      const expected = value.trace.timestampUtc.map((_, i) =>
        Object.fromEntries([
          ...[
            "timestampUtc",
            "state",
            "transitionCount",
            "rawReason",
            "operatorSuppression",
            "heldSeconds",
          ].map((key) => [key, value.trace[key][i]]),
          ...(["raw", "unsuppressedConfirmed", "confirmed"] as const).map(
            (key) => [key, value.result[key][i]],
          ),
          ...Object.entries(value.trace.processedMeans).map(([key, values]) => [
            "processedMeans." + key,
            values[i],
          ]),
        ]),
      );
      expect(actual).toEqual(expected.slice(0, 200));
      const segments = result(page).getByRole("region", {
        name: "Native held segments",
        exact: true,
      });
      const actualSegments = await segments
        .locator("table")
        .evaluate((table) => {
          const fields = [...table.querySelectorAll("thead th")]
            .map((th) => th.textContent!.trim())
            .slice(1);
          return [...table.querySelectorAll("tbody tr")].map((row) =>
            Object.fromEntries(
              [...row.querySelectorAll("td")]
                .slice(1)
                .map((cell, i) => [fields[i], JSON.parse(cell.textContent!)]),
            ),
          );
        });
      expect(actualSegments).toEqual(value.trace.segments.slice(0, 200));
      const downloads: import("@playwright/test").Download[] = [];
      page.on("download", (download) => downloads.push(download));
      await page
        .getByRole("button", {
          name: "Download original request and exact native response",
          exact: true,
        })
        .click();
      await expect.poll(() => downloads.length).toBe(2);
      for (const download of downloads) {
        const text = readFileSync((await download.path())!, "utf8");
        if (download.suggestedFilename().includes("original-request"))
          expect(text).toBe(fixture.request);
        else expect(JSON.parse(text)).toEqual(fixture.expected);
      }
    });
  for (const width of [390, 1280])
    test(`all fields accessible and keyboard local editor at${width}px and200percent`, async ({
      page,
    }) => {
      await page.setViewportSize({ width, height: 844 });
      const fixture = fcuCases.find((row) =>
        row.id.endsWith("fc04-feature-suppression-release"),
      )!;
      await load(page, fixture);
      await page.evaluate(() => {
        document.documentElement.style.fontSize = "200%";
      });
      const scroll = result(page).getByRole("region", {
        name: "Native held segments table, scroll horizontally for every field",
        exact: true,
      });
      await scroll.focus();
      await scroll.press("ArrowRight");
      await expect
        .poll(() => scroll.evaluate((el) => el.scrollLeft))
        .toBeGreaterThan(0);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth - innerWidth,
        ),
      ).toBeLessThanOrEqual(1);
      await expect(editor(page)).toHaveValue(fixture.request);
      const axe = await new AxeBuilder({ page })
        .include(".unitary-fcu")
        .analyze();
      expect(axe.violations).toEqual([]);
    });
}
