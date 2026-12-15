import {
  positive,
  observeEconomizerWorker,
  nativeTransport,
} from "./economizer-preview-client";
import { expect, test } from "@playwright/test";
import { mkdirSync, writeFileSync } from "node:fs";
import { cards, cohort } from "./economizer-w3-fixtures";
test.beforeEach(({ page }) => {
  observeEconomizerWorker(page);
});
function retain(name: string, value: unknown) {
  mkdirSync("test-results/economizer-w3", { recursive: true });
  writeFileSync(
    `test-results/economizer-w3/${name}.json`,
    JSON.stringify(value, null, 2),
  );
}
test("six native economizer workers meet unchanged warm 2000-row 5ms budget", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  test.setTimeout(120000);
  await page.goto("./#rules/openfdd.econ-1");
  const evidence = await nativeTransport(
    page,
    async (EconomizerEngine, fixtures) => {
      const rows = [];
      for (const fixture of fixtures) {
        const engine = new EconomizerEngine();
        const initial = await engine.csv({
          type: "csv",
          ruleId: fixture.ruleId,
          bytes: new TextEncoder().encode(fixture.csv).buffer,
          weatherBytes:
            fixture.weatherCsv === undefined
              ? undefined
              : new TextEncoder().encode(fixture.weatherCsv).buffer,
          clock: "timestamp_utc",
          identity: "equipment_id",
          weatherClock: "timestamp_utc",
          bindingJson: fixture.bindingJson,
          paramsJson: fixture.paramsJson,
        });
        if (initial.count !== 2000)
          throw new Error("A full 2000-row cohort is required.");
        const measured = [];
        for (let index = 0; index < 30; index++) {
          const started = performance.now();
          const snapshot = await engine.parameters(
            fixture.ruleId,
            JSON.stringify({
              ...JSON.parse(fixture.paramsJson),
              confirmationSeconds: index % 2 ? 0 : 30,
            }),
          );
          const elapsed = performance.now() - started;
          if (snapshot.count !== 2000)
            throw new Error("Native evaluation was narrowed.");
          if (index >= 5) measured.push(elapsed);
        }
        engine.close();
        const sorted = [...measured].sort((a, b) => a - b);
        rows.push({
          ruleId: fixture.ruleId,
          rows: 2000,
          warmups: 5,
          measured,
          median: sorted[12],
          p95: sorted[23],
          budgetMs: 5,
        });
      }
      return rows;
    },
    cards.map((card) => cohort(card, 2000)),
  );
  retain("worker-2000", evidence);
  for (const row of evidence) expect(row.p95, row.ruleId).toBeLessThan(5);
});
for (const pattern of ["constant", "alternating"])
  test(`2000-row ${pattern} parameter-to-complete-index-chart stays within 16.7ms`, async ({
    page,
  }) => {
    test.skip(!positive, "Explicit negative artifact mode");
    test.setTimeout(120000);
    const fixture = cohort(cards[1], 2000, pattern);
    await page.goto("./#rules/openfdd.econ-2");
    await expect(
      page.getByRole("button", {
        name: "Evaluate native economizer",
        exact: true,
      }),
    ).toBeEnabled();
    await page
      .getByLabel("Explicit economizer binding JSON", { exact: true })
      .fill(fixture.bindingJson);
    await page
      .getByLabel("Parameter overrides JSON", { exact: true })
      .fill(fixture.paramsJson);
    await page
      .getByLabel("UTC calendar timestamp column", { exact: true })
      .fill("timestamp_utc");
    await page
      .getByLabel("Equipment identity column (optional)", { exact: true })
      .fill("equipment_id");
    await page.getByLabel("History CSV", { exact: true }).setInputFiles({
      name: "actual-2000.csv",
      mimeType: "text/csv",
      buffer: Buffer.from(fixture.csv),
    });
    await page
      .getByRole("button", { name: "Evaluate native economizer", exact: true })
      .click();
    await expect(
      page.getByRole("region", {
        name: "Observation-index native result view",
        exact: true,
      }),
    ).toHaveAttribute("data-view-index", "0");
    const evidence = await page.evaluate(async (pattern) => {
      const root = document.querySelector("#economizer-workspace")!;
      const input = document.querySelector<HTMLInputElement>(
        "#econ-parameter-econ2_damper",
      )!;
      const measured = [];
      for (let iteration = 0; iteration < 20; iteration++) {
        const cutoff = iteration % 2 ? 42 : 44;
        const elapsed = await new Promise<number>((resolve, reject) =>
          requestAnimationFrame(() => {
            const began = performance.now();
            const prior = root
              .querySelector("[data-view-index]")
              ?.getAttribute("data-token");
            const timeout = setTimeout(() => {
              observer.disconnect();
              reject(new Error("Complete native chart update timed out"));
            }, 2000);
            const observer = new MutationObserver(() => {
              const ended = performance.now();
              const view = root.querySelector('[data-view-index="0"]');
              if (!view || view.getAttribute("data-token") === prior) return;
              const raw = [...view.querySelectorAll("[data-raw-index]")],
                confirmed = [
                  ...view.querySelectorAll("[data-confirmed-index]"),
                ];
              if (raw.length !== 200 || confirmed.length !== 200) return;
              for (let index = 0; index < 200; index++) {
                const expected =
                  cutoff === 42 && (pattern === "constant" || index % 2 === 1);
                if (
                  raw[index].getAttribute("data-raw-index") !== String(index) ||
                  confirmed[index].getAttribute("data-confirmed-index") !==
                    String(index) ||
                  raw[index].getAttribute("data-value") !== String(expected) ||
                  confirmed[index].getAttribute("data-value") !==
                    String(expected)
                )
                  return;
              }
              observer.disconnect();
              clearTimeout(timeout);
              resolve(ended - began);
            });
            observer.observe(root, {
              subtree: true,
              childList: true,
              attributes: true,
            });
            input.value = String(cutoff);
            input.dispatchEvent(new Event("input", { bubbles: true }));
          }),
        );
        measured.push(elapsed);
      }
      const sorted = [...measured].sort((a, b) => a - b);
      return {
        pattern,
        rows: 2000,
        visibleConsecutiveRows: 200,
        warmups: 0,
        samples: 20,
        measured,
        median: sorted[10],
        p95: sorted[18],
        budgetMs: 16.7,
      };
    }, pattern);
    retain(`ui-2000-${pattern}`, evidence);
    expect(evidence.p95).toBeLessThan(16.7);
  });
