/** Functional qualification of hand cohorts. No timing is collected here. */
import { expect, test } from "@playwright/test";
import { fcuPerformance } from "./unitary-fcu-performance-fixtures";
import {
  observeUnitaryFCUWorker,
  unitaryFCUTransport,
} from "./unitary-fcu-preview-client";
if (process.env.FCU_FIXTURE_KIND === "positive")
  for (const slug of [1, 2, 3, 4, 5])
    test(`FCU${slug} reviewed2000row complete hand cohort and clock translation`, async ({
      page,
    }) => {
      observeUnitaryFCUWorker(page);
      const base = fcuPerformance(slug);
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
      for (const revision of [0, 21]) {
        const fixture = fcuPerformance(slug, revision);
        const full = await unitaryFCUTransport(
          page,
          async (Engine, request) => {
            const engine = new Engine();
            const snapshot = await engine.evaluate(
              request.ruleId,
              request.requestJson,
            );
            const result = await engine.export(snapshot.token);
            engine.close();
            return result;
          },
          { ruleId: fixture.ruleId, requestJson: fixture.requestJson },
        );
        expect(full.requestJson).toBe(fixture.requestJson);
        expect(JSON.parse(full.resultJson)).toEqual(fixture.expected);
      }
    });
