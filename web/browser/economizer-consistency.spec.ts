import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const tableName = "Actual inputs and processed operands at the selected sample";
const table = (page: Page) => page.getByRole("table", { name: tableName });
const cell = (page: Page, attribute: string, name: string) =>
  table(page).locator(`[data-${attribute}="${name}"]`).getByRole("cell").nth(1);
async function open(page: Page, rule: string) {
  await page.goto(`/#rules/g36.mzvav.${rule}`);
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
}
async function example(page: Page, name: string, result: string) {
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption(name);
  await expect(page.getByRole("status")).toContainText(result);
}

test("FC10: signed RSS boundaries and allowance combinations use native results", async ({
  page,
}) => {
  await open(page, "fc10");
  for (const [name, result] of [
    ["positive-equality", "pass · 0 fault seconds"],
    ["negative-equality", "pass · 0 fault seconds"],
    ["positive-above", "fault · 180 fault seconds"],
    ["negative-above", "fault · 180 fault seconds"],
    ["rss-not-sum", "fault · 180 fault seconds"],
    ["rss-not-max", "pass · 0 fault seconds"],
    ["local-reference-one-kelvin", "fault · 180 fault seconds"],
    ["shared-reference-three-kelvin", "pass · 0 fault seconds"],
  ])
    await example(page, name, result);
  await expect(page.locator("#supplyFanTemperatureRise")).toHaveCount(0);
  await expect(page.locator(".katex-mathml annotation").first()).toContainText(
    "\\sqrt",
  );
});

test("FC10: unrepresentable residual is unknown and retained banks recover at 90 seconds", async ({
  page,
}) => {
  await open(page, "fc10");
  for (const name of [
    "positive-residual-overflow",
    "negative-residual-overflow",
  ]) {
    await example(page, name, "not_assessed · 0 fault seconds");
    await page.getByLabel("Inspect sample").fill("1");
    await expect(
      page.getByText(/raw unknown · confirmed unknown/),
    ).toBeVisible();
  }
  await example(
    page,
    "arithmetic-unknown-retains-banks",
    "fault · 90 fault seconds",
  );
  await page.getByLabel("Inspect sample").fill("1");
  await expect(page.getByText(/raw unknown · confirmed unknown/)).toBeVisible();
  await expect(
    cell(page, "diagnostic", "averagedMixedAirTemperature"),
  ).not.toContainText("unknown");
  await page.getByLabel("Inspect sample").fill("2");
  await expect(
    page.getByText(/00:01:30Z · raw true · confirmed true/),
  ).toBeVisible();
});

test("FC11: strict boundary, fan correction and explicit reference allowance remain distinct", async ({
  page,
}) => {
  await open(page, "fc11");
  for (const [name, result] of [
    ["strict-equality", "pass · 0 fault seconds"],
    ["strict-below", "fault · 180 fault seconds"],
    ["strict-above", "pass · 0 fault seconds"],
    ["positive-fan-sign", "pass · 0 fault seconds"],
    ["zero-fan-outside-path", "fault · 180 fault seconds"],
    ["local-reference-one-kelvin", "fault · 180 fault seconds"],
    ["shared-reference-three-kelvin", "pass · 0 fault seconds"],
    ["finite-sides-fault", "fault · 120 fault seconds"],
    ["finite-sides-healthy", "pass · 0 fault seconds"],
  ])
    await example(page, name, result);
});

test("FC11: OAT history and current controller target require no measured SAT or MAT", async ({
  page,
}) => {
  await open(page, "fc11");
  const diagram = page.getByRole("img", {
    name: "Air handler signal locations",
  });
  for (const role of [
    "discharge_air_temperature",
    "mixed_air_temperature",
    "heating_valve_position_command",
  ]) {
    await expect(diagram.locator(`#point-${role}`)).toHaveCount(0);
    await expect(
      table(page).locator(`[data-input-role="${role}"]`),
    ).toHaveCount(0);
  }
  await expect(
    diagram.locator("#point-discharge_air_temperature_setpoint rect"),
  ).toHaveCount(1);
  await example(page, "outdoor-mean-not-current", "fault · 60 fault seconds");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    cell(page, "input-role", "outdoor_air_temperature_reference"),
  ).toHaveText("20 °C");
  await expect(
    cell(page, "diagnostic", "averagedOutdoorAirTemperature"),
  ).toHaveText("10");
  await example(page, "current-setpoint-not-mean", "pass · 0 fault seconds");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    cell(page, "input-role", "discharge_air_temperature_setpoint"),
  ).toHaveText("5 °C");
  await expect(
    cell(page, "diagnostic", "averagedOutdoorAirTemperature"),
  ).toHaveText("10");
  const violations = (
    await new AxeBuilder({ page }).analyze()
  ).violations.filter((item) =>
    ["serious", "critical"].includes(item.impact || ""),
  );
  expect(violations).toEqual([]);
});

test("FC12: equality faults in all three supported states without breaking their confirmation streak", async ({
  page,
}) => {
  await open(page, "fc12");
  for (const state of [2, 3, 4]) {
    await example(page, `equality-state-${state}`, "fault · 180 fault seconds");
    await expect(cell(page, "input-role", "operating_state")).toContainText(
      String(state),
    );
  }
  await example(
    page,
    "supported-transitions-preserve-streak",
    "fault · 60 fault seconds",
  );
  await page.getByLabel("Inspect sample").fill("1");
  await expect(page.getByText(/raw true · confirmed false/)).toBeVisible();
  await page.getByLabel("Inspect sample").fill("2");
  await expect(cell(page, "input-role", "operating_state")).toContainText("4");
  await expect(page.getByText(/raw true · confirmed true/)).toBeVisible();
});

test("FC12: finite-side comparisons and literal fan correction preserve source arithmetic", async ({
  page,
}) => {
  await open(page, "fc12");
  for (const [name, result] of [
    ["finite-sides-fault", "fault · 120 fault seconds"],
    ["finite-sides-healthy", "pass · 0 fault seconds"],
    ["positive-fan-sign", "pass · 0 fault seconds"],
    ["outside-pair-zero-fan", "fault · 180 fault seconds"],
  ])
    await example(page, name, result);
});

test("FC12: independent processed SAT and MAT differ from their current samples", async ({
  page,
}) => {
  await open(page, "fc12");
  for (const [name, role, diagnostic, current, mean] of [
    [
      "supply-mean-not-current",
      "discharge_air_temperature",
      "averagedSupplyAirTemperature",
      "20 °C",
      "30",
    ],
    [
      "mixed-mean-not-current",
      "mixed_air_temperature",
      "averagedMixedAirTemperature",
      "30 °C",
      "20",
    ],
  ]) {
    await example(page, name, "fault · 60 fault seconds");
    await page.getByLabel("Inspect sample").fill("1");
    await expect(cell(page, "input-role", role)).toHaveText(current);
    await expect(cell(page, "diagnostic", diagnostic)).toHaveText(mean);
    await expect(
      table(page).locator(`[data-diagnostic="${diagnostic}"]`),
    ).toHaveAttribute("data-operand-role", role);
  }
});

for (const id of ["fc10", "fc11", "fc12"]) {
  test(`${id}: mobile logic remains readable and keyboard scroll stays inside the page`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await open(page, id);
    const viewer = page.getByRole("region", {
      name: "Rule expression diagram viewer",
      exact: true,
    });
    const dimensions = await viewer.evaluate((element) => {
      const svg = element.querySelector("svg")!;
      const text = svg.querySelector("text")!;
      return {
        body: document.documentElement.scrollWidth,
        width: element.clientWidth,
        content: element.scrollWidth,
        font:
          (parseFloat(getComputedStyle(text).fontSize) *
            svg.getBoundingClientRect().width) /
          svg.viewBox.baseVal.width,
      };
    });
    expect(dimensions.body).toBeLessThanOrEqual(390);
    expect(dimensions.font).toBeGreaterThanOrEqual(12);
    expect(dimensions.content).toBeGreaterThan(dimensions.width);
    for (
      let i = 0;
      i < 70 &&
      !(await viewer.evaluate((element) => element === document.activeElement));
      i++
    )
      await page.keyboard.press("Tab");
    await expect(viewer).toBeFocused();
    await page.keyboard.press("ArrowRight");
    await expect
      .poll(() => viewer.evaluate((element) => element.scrollLeft))
      .toBeGreaterThan(0);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
    await expect(page.locator(".katex-error")).toHaveCount(0);
    expect(errors).toEqual([]);
  });
}
