import { expect, test } from "@playwright/test";
import { writeFileSync } from "node:fs";
import { fcuPerformance } from "../browser/unitary-fcu-performance-fixtures";
import { measureFCUUI } from "../browser/unitary-fcu-performance-dom";
import {
  observeUnitaryFCUWorker,
  unitaryFCUTransport,
} from "../browser/unitary-fcu-preview-client";
for (const slug of [1, 2, 3, 4, 5])
  test(`FCU${slug} true2000 worker5ms and BOTH complete200recordpanels16.7ms`, async ({
    page,
  }, info) => {
    observeUnitaryFCUWorker(page);
    const fixtures = Array.from({ length: 30 }, (_, i) =>
        fcuPerformance(slug, i + 1),
      ),
      base = fcuPerformance(slug);
    await page.goto("./#rules/" + base.ruleId);
    await page
      .getByLabel("Original FCU request JSON", { exact: true })
      .fill(base.requestJson);
    await page
      .getByRole("button", { name: "Evaluate native FCU", exact: true })
      .click();
    await expect(
      page.getByRole("region", {
        name: "Complete native FCU result",
        exact: true,
      }),
    ).toBeVisible();
    const worker = await unitaryFCUTransport(
      page,
      async (Engine, fixtures) => {
        const engine = new Engine(),
          measured: number[] = [];
        await engine.boot(fixtures[0].ruleId);
        for (let i = 0; i < 30; i++) {
          const began = performance.now();
          const snapshot = await engine.evaluate(
            fixtures[i].ruleId,
            fixtures[i].requestJson,
          );
          const elapsed = performance.now() - began;
          if (
            snapshot.rowCount !== 2000 ||
            snapshot.segmentCount !== 1999 ||
            snapshot.rows.rows.length !== 200 ||
            snapshot.segments.rows.length !== 200
          )
            throw new Error("Full native history and both panels required");
          if (i >= 5) measured.push(elapsed);
        }
        engine.close();
        const sorted = [...measured].sort((a, b) => a - b);
        return {
          measured,
          warmups: 5,
          samples: 25,
          p95: sorted[23],
          median: sorted[12],
          budgetMs: 5,
        };
      },
      fixtures.map(({ ruleId, requestJson }) => ({ ruleId, requestJson })),
    );
    const workerPath = info.outputPath("worker-first.json");
    writeFileSync(workerPath, JSON.stringify(worker, null, 2));
    await info.attach("worker-first", {
      path: workerPath,
      contentType: "application/json",
    });
    const ui = await page.evaluate(
      measureFCUUI,
      fixtures.map(({ requestJson, rows, segments }) => ({
        requestJson,
        rows,
        segments,
      })),
    );
    const path = info.outputPath("native-performance.json");
    writeFileSync(
      path,
      JSON.stringify({ ruleId: base.ruleId, worker, ui }, null, 2),
    );
    await info.attach("native-performance", {
      path,
      contentType: "application/json",
    });
    expect(worker.p95).toBeLessThan(5);
    expect(ui.p95).toBeLessThan(16.7);
  });
