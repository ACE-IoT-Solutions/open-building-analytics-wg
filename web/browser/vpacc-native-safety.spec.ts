import { expect, test } from "@playwright/test";
import { vpaccCards, vpaccRequests } from "./vpacc-native-fixtures";
import { vpaccCohort } from "./vpacc-native-cohorts";
import { observeVpaccWorker, vpaccTransport } from "./vpacc-preview-client";
test.beforeEach(({ page }) => observeVpaccWorker(page));
test("native configuration and structure precede malformed CSV; fragments refuse injection", async ({
  page,
}) => {
  await page.goto("./#rules/vpacc.airflow");
  const results = await vpaccTransport(
    page,
    async (Engine, source) => {
      const engine = new Engine();
      const binding = JSON.parse(source).vpaccBinding;
      const bytes = () => new TextEncoder().encode('"unterminated').buffer;
      const failures = [];
      for (const [id, configuration, params] of [
        ["vpacc.unknown", "poison", "poison"],
        ["vpacc.airflow", "{}", "{}"],
        ["vpacc.airflow", JSON.stringify(binding), '{"coverageFloor":2}'],
        ["vpacc.airflow", JSON.stringify(binding), '{},"coverageFloor":0'],
      ]) {
        try {
          await engine.csv(id, bytes(), configuration, params);
          failures.push(null);
        } catch (error) {
          failures.push({
            code: (error as { code: string }).code,
            path: (error as { path: string }).path,
          });
        }
      }
      binding.structural.pressureIndependent = false;
      const snapshot = await engine.csv(
        "vpacc.airflow",
        bytes(),
        JSON.stringify(binding),
        "{}",
        0,
      );
      const result = JSON.parse(
        (await engine.export(snapshot.token)).resultJson,
      );
      engine.close();
      return { failures, result };
    },
    vpaccRequests[0],
  );
  expect(results.failures[0]?.code).not.toBe("invalid_csv");
  expect(results.failures[1]).toEqual({
    code: "invalid_configuration",
    path: "/vpaccBinding/policyId",
  });
  expect(results.failures[2]).toEqual({
    code: "invalid_parameter",
    path: "/params/coverageFloor",
  });
  expect(results.failures[3]).not.toBeNull();
  expect(results.result.raw).toEqual([]);
  expect(results.result.summary.status).toBe("not_applicable");
});
test("long full native history has bounded consecutive rows with original broad clocks", async ({
  page,
}) => {
  await page.goto("./#rules/vpacc.airflow");
  const cohort = vpaccCohort(vpaccCards[0], 10000);
  cohort.frame.timestamps = cohort.frame.timestamps.map(
    (clock) => "0001" + clock.slice(4),
  );
  const actual = await vpaccTransport(
    page,
    async (Engine, fixture) => {
      const engine = new Engine();
      const snapshot = await engine.fragments(
        fixture.ruleId,
        JSON.stringify(fixture.frame),
        JSON.stringify(fixture.binding),
        "{}",
        0,
      );
      const output = JSON.parse(
        (await engine.export(snapshot.token)).resultJson,
      );
      const view = await engine.window(snapshot.token, 9800, 200);
      let refused = false;
      try {
        await engine.window(snapshot.token, 0, 201);
      } catch {
        refused = true;
      }
      engine.close();
      return { snapshot, output, view, refused };
    },
    cohort,
  );
  expect(actual.snapshot.count).toBe(10000);
  expect(actual.output.raw).toHaveLength(10000);
  expect(actual.view.rows).toHaveLength(200);
  for (const row of actual.view.rows) {
    expect(row.timestamp).toBe(cohort.frame.timestamps[row.index]);
    for (const key of [
      "error",
      "normalizedScore",
      "upperCusum",
      "lowerCusum",
      "rowReason",
      "resetReasons",
      "occupiedState",
      "occupiedElapsedMicroseconds",
      "upperCrossing",
      "lowerCrossing",
    ])
      expect(row[key as keyof typeof row]).toEqual(
        actual.output.diagnostics[key][row.index],
      );
    expect(row.raw).toBe(actual.output.raw[row.index]);
    expect(row.confirmed).toBe(actual.output.confirmed[row.index]);
  }
  expect(actual.refused).toBe(true);
  await page
    .getByLabel("Explicit structural, thermal and calibration binding JSON", {
      exact: true,
    })
    .fill(JSON.stringify(cohort.binding));
  await page
    .getByLabel("Original typed frame JSON", { exact: true })
    .fill(JSON.stringify(cohort.frame));
  await page
    .getByRole("button", { name: "Evaluate native VPACC", exact: true })
    .click();
  const view = page.getByRole("region", {
    name: "Native signed VPACC observation view",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  await expect(view.locator("[data-upper-index]")).toHaveCount(200);
  await page
    .getByLabel("VPACC original row index", { exact: true })
    .fill("9999");
  await expect(view).toHaveAttribute("data-view-index", "9999");
  await expect(view.locator("[data-vpacc-clock]")).toContainText(
    cohort.frame.timestamps[9999],
  );
  expect(await view.locator("[data-upper-index]").count()).toBeLessThanOrEqual(
    200,
  );
  expect(await view.locator("svg").innerHTML()).not.toMatch(/NaN|Infinity/);
});
test("commissioned lesson preserves hand teaching and links all three native workspaces", async ({
  page,
}) => {
  await page.goto("./#learn/cusum");
  const links = page.getByRole("complementary", {
    name: "Native commissioned VPACC batches",
  });
  for (const card of vpaccCards)
    await expect(links.locator(`a[href="#rules/${card.id}"]`)).toBeVisible();
});
test("owned syntax reruns match fresh stateless requests and release failed snapshots", async ({
  page,
}) => {
  await page.goto("./#rules/vpacc.airflow");
  const results = await vpaccTransport(
    page,
    async (Engine, fixtures) => {
      const results = [];
      for (const fixture of fixtures) {
        const retained = new Engine(),
          fresh = new Engine(),
          independent = new Engine();
        const frame = JSON.stringify(fixture.frame),
          binding = JSON.stringify(fixture.binding);
        let snapshot = await retained.fragments(
          fixture.ruleId,
          frame,
          binding,
          "{}",
        );
        const other = await independent.fragments(
          fixture.ruleId,
          frame,
          binding,
          "{}",
        );
        for (const params of [
          "{}",
          '{"coverageFloor":1}',
          '{"coverageFloor":0}',
          ["{}"],
          [["{}"]],
          null,
          ["null"],
        ]) {
          snapshot = await retained.parameters(
            fixture.ruleId,
            params as unknown as string,
          );
          const request = `{"params":${params},"vpaccBinding":${binding},"frame":${frame}}`;
          const expected = await fresh.evaluate(fixture.ruleId, request);
          const actual = await retained.export(snapshot.token);
          const reference = await fresh.export(expected.token);
          results.push(
            actual.resultJson === reference.resultJson &&
              actual.requestJson === request,
          );
        }
        for (const params of [
          '{"coverageFloor":2}',
          '{"coverageFloor":{"$serde_json::private::Number":"0"}}',
          '{},"escape":0',
        ]) {
          try {
            await retained.parameters(fixture.ruleId, params);
            results.push(false);
          } catch {
            results.push(true);
          }
          try {
            await retained.export(snapshot.token);
            results.push(false);
          } catch {
            results.push(true);
          }
          snapshot = await retained.parameters(fixture.ruleId, "{}");
        }
        const before = await independent.export(other.token);
        await retained.invalidate();
        snapshot = await retained.parameters(fixture.ruleId, "{}");
        results.push(
          (await retained.export(snapshot.token)).resultJson ===
            before.resultJson,
        );
        await retained.clear();
        try {
          await retained.parameters(fixture.ruleId, "{}");
          results.push(false);
        } catch (error) {
          results.push((error as { path: string }).path === "/frame");
        }
        results.push(
          (await independent.export(other.token)).resultJson ===
            before.resultJson,
        );
        retained.close();
        fresh.close();
        independent.close();
      }
      return results;
    },
    vpaccCards.map((card) => vpaccCohort(card, 2000)),
  );
  expect(results.length).toBe(48);
  expect(results.every(Boolean)).toBe(true);
});
