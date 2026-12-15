import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("FC05: source equation and SAT after the supply fan", async ({ page }) => {
  await page.goto("/#rules/g36.mzvav.fc05");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Supply air too cold in heating state",
  );
  const math = page.locator(".katex-mathml annotation").first();
  await expect(math).toContainText("\\le");
  await expect(page.locator(".katex-error")).toHaveCount(0);
  const diagram = page.getByRole("img", {
    name: "Air handler signal locations",
  });
  for (const role of ["discharge_air_temperature", "mixed_air_temperature"])
    await expect(diagram.locator(`#point-${role} circle`)).toHaveCount(1);
  const state = diagram.locator("#point-operating_state");
  await expect(state).toHaveAttribute("data-binding-kind", "controller");
  await expect(state.locator("rect")).toHaveCount(1);
  await expect(state.locator("circle, line")).toHaveCount(0);
  const sat = diagram.locator("#point-discharge_air_temperature circle");
  const fan = diagram.locator("circle[cx='530'][r='30']");
  expect(Number(await sat.getAttribute("cx"))).toBeGreaterThan(
    Number(await fan.getAttribute("cx")),
  );
  await expect(diagram.locator("#point-operating_state text")).toHaveText(
    "Supplied diagnostic state",
  );
  const violations = (
    await new AxeBuilder({ page }).analyze()
  ).violations.filter((item) =>
    ["serious", "critical"].includes(item.impact || ""),
  );
  expect(violations).toEqual([]);
});

test("FC05: native supply mean differs from current sensor and unsupported state excludes time", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/#rules/g36.mzvav.fc05");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const examples = page.getByRole("combobox", { name: "Example", exact: true });
  await examples.selectOption("independent-window-durations");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  await page.getByLabel("Inspect sample").fill("3");
  const table = page.getByRole("table", {
    name: "Actual inputs and processed operands at the selected sample",
  });
  await expect(
    table
      .locator('[data-input-role="discharge_air_temperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("22 °C");
  const mean = table.locator(
    '[data-diagnostic="averagedSupplyAirTemperature"]',
  );
  await expect(mean).toHaveAttribute(
    "data-operand-role",
    "discharge_air_temperature",
  );
  await expect(mean.getByRole("cell").nth(1)).toHaveText("16");
  await expect(
    table
      .locator('[data-input-role="operating_state"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("1");
  await examples.selectOption("all-unsupported-states");
  await expect(page.getByRole("status")).toContainText(
    "not_applicable · 0 fault seconds",
  );
  await expect(
    page.locator("p").filter({ hasText: "Covered 0 of 0 running seconds" }),
  ).toBeVisible();
  await expect(
    page
      .locator("p")
      .filter({ hasText: "Assessment reason: operating state not applicable" }),
  ).toBeVisible();
  expect(errors).toEqual([]);
});
