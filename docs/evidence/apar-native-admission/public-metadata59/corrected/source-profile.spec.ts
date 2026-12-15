import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const id of ["openfdd.fc1", "openfdd.fc4", "openfdd.fc6"]) {
  test(`${id}: inspect source semantics with actual native batch capture`, async ({
    page,
  }) => {
    const errors: string[] = [];
    const workerCalls: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("worker", (worker) => workerCalls.push(worker.url()));
    await page.goto(`/open-building-analytics-wg/#rules/${id}`);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    const definition = page.getByRole("region", {
      name: "Source-profile definition and limits",
    });
    await expect(definition).toContainText("openfdd-postgres-16b34032-v1");
    await expect(
      page.getByRole("region", { name: "Actual native Source execution" }),
    ).toBeVisible();
    await expect(definition).toContainText("finite numeric binary64");
    await expect(
      page.getByRole("img", { name: "Air handler signal locations" }),
    ).toHaveCount(0);
    await expect(page.getByLabel(/^Example/)).toBeVisible();
    await expect(page.locator(".katex-error")).toHaveCount(0);
    await expect(
      page.getByText("Exact source summary decimals and nulls", {
        exact: false,
      }),
    ).toBeVisible();
    if (id === "openfdd.fc4") {
      await expect(
        page.getByText(
          "This source condition is an explicitly numbered procedure.",
          { exact: false },
        ),
      ).toBeVisible();
      await expect(page.locator("ol li").first()).toBeVisible();
      await expect(
        page.getByRole("img", { name: /Source expression graph/ }),
      ).toHaveCount(0);
    } else {
      await expect(
        page.getByRole("img", { name: /Source expression graph/ }),
      ).toBeVisible();
      await expect(
        definition.getByRole("region", { name: "Source-wire operand table" }),
      ).toContainText("wire.");
    }
    const downloaded = await (
      await page.request.get(`/open-building-analytics-wg/rules/${id}.json`)
    ).json();
    expect(downloaded.pipeline.profile.id).toBe("openfdd-postgres-16b34032-v1");
    expect(downloaded.implementations.rust.status).toBe("implemented");
    expect(workerCalls.length).toBeGreaterThan(0);
    expect(errors).toEqual([]);
  });
}

test("source bindings remain readable and keyboard scrollable on a 390px page", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/open-building-analytics-wg/#rules/openfdd.fc6");
  const table = page.getByRole("region", { name: "Source-wire operand table" });
  await table.scrollIntoViewIfNeeded();
  await table.focus();
  await page.keyboard.press("ArrowRight");
  await expect
    .poll(() => table.evaluate((node) => node.scrollLeft))
    .toBeGreaterThan(0);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  const violations = (
    await new AxeBuilder({ page }).analyze()
  ).violations.filter((item) =>
    ["serious", "critical"].includes(item.impact || ""),
  );
  expect(violations).toEqual([]);
});

test("every source-profile definition has a rendered library page", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const catalog = await (await page.request.get("/open-building-analytics-wg/rules.json")).json();
  const definitions = catalog.rules.filter(
    (rule: { family: string }) => rule.family === "openfdd",
  );
  expect(definitions).toHaveLength(15);
  for (const definition of definitions) {
    await page.goto(`/open-building-analytics-wg/#rules/${definition.id}`);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      definition.title,
    );
    await expect(
      page.getByRole("region", {
        name: "Source-profile definition and limits",
      }),
    ).toBeVisible();
    await expect(page.locator(".katex-error")).toHaveCount(0);
  }
  expect(errors).toEqual([]);
});
