import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const tableName = "Actual inputs and processed operands at the selected sample";

test("FC07: controller bindings are distinct from physical feedback", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc07");
  const diagram = page.getByRole("img", {
    name: "Air handler signal locations",
  });
  for (const role of [
    "discharge_air_temperature_setpoint",
    "heating_valve_position_command",
  ]) {
    const point = diagram.locator(`#point-${role}`);
    await expect(point.locator("rect")).toHaveCount(1);
    await expect(point.locator("circle, line")).toHaveCount(0);
    await expect(point.locator("text")).toBeVisible();
  }
  await expect(
    diagram.locator("#point-discharge_air_temperature circle"),
  ).toHaveCount(1);
  await expect(
    page.getByText(/Square markers identify required controller setpoints,/),
  ).toBeVisible();
  await expect(page.locator(".katex-error")).toHaveCount(0);
  const violations = (
    await new AxeBuilder({ page }).analyze()
  ).violations.filter((item) =>
    ["serious", "critical"].includes(item.impact || ""),
  );
  expect(violations).toEqual([]);
});

test("FC07: strict temperature, inclusive percent command and invalid domain stay distinct", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc07");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  for (const [example, result] of [
    ["temperature-equality", "pass · 0 fault seconds"],
    ["command-equality", "fault · 180 fault seconds"],
    ["command-below", "pass · 0 fault seconds"],
    ["command-above-hundred", "not_assessed · 0 fault seconds"],
    ["no-fraction-inference", "pass · 0 fault seconds"],
  ]) {
    await select.selectOption(example);
    await expect(page.getByRole("status")).toContainText(result);
  }
  const table = page.getByRole("table", { name: tableName });
  await expect(
    table
      .locator('[data-input-role="heating_valve_position_command"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("0.99 %");
  await select.selectOption("sat-mean-not-current");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  await expect(
    table
      .locator('[data-input-role="discharge_air_temperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("20 °C");
  await expect(
    table
      .locator('[data-diagnostic="averagedSupplyAirTemperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("10");
  await select.selectOption("current-setpoint-not-mean");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(page.getByRole("status")).toContainText(
    "pass · 0 fault seconds",
  );
  await expect(
    table
      .locator('[data-input-role="discharge_air_temperature_setpoint"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("10 °C");
  await expect(
    table
      .locator('[data-diagnostic="averagedSupplyAirTemperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("10");
});

test("FC08: both RSS boundaries, allowance combination and fan placement use the native worker", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc08");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  for (const [example, result] of [
    ["positive-equality", "pass · 0 fault seconds"],
    ["negative-equality", "pass · 0 fault seconds"],
    ["positive-above", "fault · 180 fault seconds"],
    ["negative-above", "fault · 180 fault seconds"],
    ["rss-not-error-sum", "fault · 180 fault seconds"],
    ["rss-not-maximum-error", "pass · 0 fault seconds"],
    ["positive-fan-rise-sign", "pass · 0 fault seconds"],
    ["outside-pair-zero-fan-rise", "fault · 180 fault seconds"],
  ]) {
    await select.selectOption(example);
    await expect(page.getByRole("status")).toContainText(result);
  }
  await expect(page.locator("#supplyFanTemperatureRise")).toHaveValue("0");
  await expect(page.locator(".katex-mathml annotation").first()).toContainText(
    "\\sqrt",
  );
  await expect(page.locator(".katex-error")).toHaveCount(0);
});

test("FC08: SAT and MAT independently retain past means when current observations change", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc08");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  const table = page.getByRole("table", { name: tableName });
  for (const [example, role, diagnostic, current, mean] of [
    [
      "sat-mean-not-current",
      "discharge_air_temperature",
      "averagedSupplyAirTemperature",
      "20 °C",
      "28",
    ],
    [
      "mat-mean-not-current",
      "mixed_air_temperature",
      "averagedMixedAirTemperature",
      "28 °C",
      "20",
    ],
  ]) {
    await select.selectOption(example);
    await page.getByLabel("Inspect sample").fill("1");
    await expect(page.getByRole("status")).toContainText("60 fault seconds");
    await expect(
      table.locator(`[data-input-role="${role}"]`).getByRole("cell").nth(1),
    ).toHaveText(current);
    const processed = table.locator(`[data-diagnostic="${diagnostic}"]`);
    await expect(processed).toHaveAttribute("data-operand-role", role);
    await expect(processed.getByRole("cell").nth(1)).toHaveText(mean);
  }
  await select.selectOption("independent-changing-means");
  await page.getByLabel("Inspect sample").fill("2");
  await expect(
    table
      .locator('[data-diagnostic="averagedSupplyAirTemperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("40");
  await expect(
    table
      .locator('[data-diagnostic="averagedMixedAirTemperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("22");
});

for (const id of ["g36.mzvav.fc07", "g36.mzvav.fc08", "g36.mzvav.fc09"]) {
  test(`${id}: mobile labels remain readable and diagram pans by keyboard`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`/#rules/${id}`);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    const viewer = page.getByRole("region", {
      name: "Air handler diagram viewer",
      exact: true,
    });
    const geometry = await viewer.evaluate((element) => {
      const svg = element.querySelector("svg")!;
      const text = svg.querySelector(
        "#point-discharge_air_temperature text, #point-outdoor_air_temperature_reference text",
      )!;
      return {
        page: document.documentElement.scrollWidth,
        font:
          (parseFloat(getComputedStyle(text).fontSize) *
            svg.getBoundingClientRect().width) /
          svg.viewBox.baseVal.width,
        width: element.clientWidth,
        content: element.scrollWidth,
      };
    });
    expect(geometry.page).toBeLessThanOrEqual(390);
    expect(geometry.font).toBeGreaterThanOrEqual(12);
    expect(geometry.content).toBeGreaterThan(geometry.width);
    for (
      let index = 0;
      index < 60 &&
      !(await viewer.evaluate((element) => element === document.activeElement));
      index++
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
    expect(errors).toEqual([]);
  });
}

test("FC09: controller target alone creates no SAT, MAT or heating-command evidence", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc09");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const diagram = page.getByRole("img", {
    name: "Air handler signal locations",
  });
  const table = page.getByRole("table", { name: tableName });
  for (const role of [
    "discharge_air_temperature",
    "mixed_air_temperature",
    "heating_valve_position_command",
  ]) {
    await expect(diagram.locator(`#point-${role}`)).toHaveCount(0);
    await expect(table.locator(`[data-input-role="${role}"]`)).toHaveCount(0);
  }
  const target = diagram.locator("#point-discharge_air_temperature_setpoint");
  await expect(target.locator("rect")).toHaveCount(1);
  await expect(target.locator("circle, line")).toHaveCount(0);
  await expect(
    page.getByText(
      /Square markers identify required controller setpoints, commands or caller-supplied diagnostic context/,
    ),
  ).toBeVisible();
  await expect(page.locator("#supplyAirError")).toBeVisible();
  await expect(page.locator(".katex-error")).toHaveCount(0);
  const violations = (
    await new AxeBuilder({ page }).analyze()
  ).violations.filter((item) =>
    ["serious", "critical"].includes(item.impact || ""),
  );
  expect(violations).toEqual([]);
});

test("FC09: strict boundary, fan path and explicit shared-reference allowance remain distinct", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc09");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  for (const [example, result] of [
    ["strict-equality", "pass · 0 fault seconds"],
    ["strict-above", "fault · 180 fault seconds"],
    ["local-reference-one-kelvin", "fault · 180 fault seconds"],
    ["shared-reference-three-kelvin", "pass · 0 fault seconds"],
    ["positive-fan-sign", "fault · 180 fault seconds"],
    ["zero-fan-rise-outside-path", "pass · 0 fault seconds"],
    ["sat-error-is-parameter-not-sensor", "pass · 0 fault seconds"],
  ]) {
    await select.selectOption(example);
    await expect(page.getByRole("status")).toContainText(result);
  }
  await expect(page.locator("#supplyAirError")).toHaveValue("3");
});

test("FC09: actual OAT mean and current setpoint are different native operands", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc09");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  const table = page.getByRole("table", { name: tableName });
  await select.selectOption("outdoor-mean-not-current");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    table
      .locator('[data-input-role="outdoor_air_temperature_reference"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("16 °C");
  const mean = table.locator(
    '[data-diagnostic="averagedOutdoorAirTemperature"]',
  );
  await expect(mean).toHaveAttribute(
    "data-operand-role",
    "outdoor_air_temperature_reference",
  );
  await expect(mean.getByRole("cell").nth(1)).toHaveText("24");
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  await select.selectOption("current-setpoint-not-mean");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    table
      .locator('[data-input-role="discharge_air_temperature_setpoint"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("30 °C");
  await expect(mean.getByRole("cell").nth(1)).toHaveText("24");
  await expect(page.getByRole("status")).toContainText(
    "pass · 0 fault seconds",
  );
});
