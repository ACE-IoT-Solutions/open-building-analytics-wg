import { expect, test } from "@playwright/test";
import { writeFileSync } from "node:fs";
import { vpaccCards } from "./vpacc-native-fixtures";
import { vpaccCohort } from "./vpacc-native-cohorts";
import { observeVpaccWorker, vpaccTransport } from "./vpacc-preview-client";
test.beforeEach(({ page }) => observeVpaccWorker(page));
test("three native VPACC workers meet unchanged true2000-row 5ms budget", async ({
  page,
}, info) => {
  await page.goto("./#rules/vpacc.airflow");
  const evidence = await vpaccTransport(
    page,
    async (Engine, fixtures) => {
      const results = [];
      for (const fixture of fixtures) {
        const engine = new Engine();
        const initial = await engine.fragments(
          fixture.ruleId,
          JSON.stringify(fixture.frame),
          JSON.stringify(fixture.binding),
          "{}",
        );
        if (initial.count !== 2000)
          throw new Error("Full 2000 observations required");
        const measured = [];
        for (let index = 0; index < 30; index++) {
          const began = performance.now();
          const snapshot = await engine.parameters(
            fixture.ruleId,
            JSON.stringify({ coverageFloor: index % 2 }),
          );
          const elapsed = performance.now() - began;
          if (snapshot.count !== 2000)
            throw new Error("Native evaluation narrowed");
          if (index >= 5) measured.push(elapsed);
        }
        const output = JSON.parse(
          (
            await engine.export(
              (await engine.parameters(fixture.ruleId, "{}")).token,
            )
          ).resultJson,
        );
        if (
          output.raw.length !== 2000 ||
          output.diagnostics.upperCusum.length !== 2000
        )
          throw new Error("Incomplete native rich output");
        engine.close();
        const sorted = [...measured].sort((a, b) => a - b);
        results.push({
          ruleId: fixture.ruleId,
          rows: 2000,
          warmups: 5,
          samples: 25,
          measured,
          median: sorted[12],
          p95: sorted[23],
          budgetMs: 5,
        });
      }
      return results;
    },
    vpaccCards.map((card) => vpaccCohort(card, 2000)),
  );
  const file = info.outputPath("vpacc-worker-2000.json");
  writeFileSync(file, JSON.stringify(evidence, null, 2));
  await info.attach("vpacc-worker-2000", {
    path: file,
    contentType: "application/json",
  });
  for (const row of evidence) expect(row.p95, row.ruleId).toBeLessThan(5);
});
test("2000-row parameter-to-complete200-row signed native chart meets unchanged16.7ms budget", async ({
  page,
}, info) => {
  const fixture = vpaccCohort(vpaccCards[0], 2000);
  await page.goto("./#rules/vpacc.airflow");
  await page
    .getByLabel("Explicit structural, thermal and calibration binding JSON", {
      exact: true,
    })
    .fill(JSON.stringify(fixture.binding));
  await page
    .getByLabel("Original typed frame JSON", { exact: true })
    .fill(JSON.stringify(fixture.frame));
  await page
    .getByRole("button", { name: "Evaluate native VPACC", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Native signed VPACC observation view",
      exact: true,
    }),
  ).toHaveAttribute("data-view-index", "0");
  const expected = await vpaccTransport(
    page,
    async (Engine, input) => {
      const engine = new Engine();
      const snapshot = await engine.fragments(
        input.ruleId,
        JSON.stringify(input.frame),
        JSON.stringify(input.binding),
        "{}",
        0,
      );
      const view = await engine.window(snapshot.token, 0, 200);
      engine.close();
      return view.rows;
    },
    fixture,
  );
  const evidence = await page.evaluate(async (expected) => {
    const root = document.querySelector("#vpacc-workspace")!;
    const input = document.querySelector<HTMLInputElement>(
      "#vpacc-coverage-floor",
    )!;
    const measured = [];
    for (let iteration = 0; iteration < 20; iteration++) {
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
            const upper = [...view.querySelectorAll("[data-upper-index]")],
              lower = [...view.querySelectorAll("[data-lower-index]")];
            if (
              upper.length !== 200 ||
              lower.length !== 200 ||
              view.querySelectorAll("[data-limit]").length !== 2
            )
              return;
            for (let index = 0; index < 200; index++) {
              if (
                upper[index].getAttribute("data-upper-index") !==
                  String(index) ||
                lower[index].getAttribute("data-lower-index") !==
                  String(index) ||
                upper[index].getAttribute("data-value") !==
                  String(expected[index].upperCusum) ||
                lower[index].getAttribute("data-value") !==
                  String(expected[index].lowerCusum)
              )
                return;
            }
            if (
              !root
                .querySelector('[aria-label="Rich native VPACC assessment"]')
                ?.textContent?.includes("2000 original")
            )
              return;
            observer.disconnect();
            clearTimeout(timeout);
            resolve(ended - began);
          });
          observer.observe(root, {
            subtree: true,
            childList: true,
            attributes: true,
          });
          input.value = String(iteration % 2);
          input.dispatchEvent(new Event("input", { bubbles: true }));
        }),
      );
      measured.push(elapsed);
    }
    const sorted = [...measured].sort((a, b) => a - b);
    return {
      rows: 2000,
      visibleConsecutiveRows: 200,
      warmups: 0,
      samples: 20,
      measured,
      median: sorted[10],
      p95: sorted[18],
      budgetMs: 16.7,
    };
  }, expected);
  const file = info.outputPath("vpacc-ui-2000.json");
  writeFileSync(file, JSON.stringify(evidence, null, 2));
  await info.attach("vpacc-ui-2000", {
    path: file,
    contentType: "application/json",
  });
  expect(evidence.p95).toBeLessThan(16.7);
});
