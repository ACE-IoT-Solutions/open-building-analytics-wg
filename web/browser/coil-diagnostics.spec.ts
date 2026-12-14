import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const tableName = "Actual inputs and processed operands at the selected sample";
const table = (page: Page) => page.getByRole("table", { name: tableName });
const cell = (page: Page, attribute: string, name: string) =>
  table(page).locator(`[data-${attribute}="${name}"]`).getByRole("cell").nth(1);
async function open(page: Page, id: string) {
  await page.goto(`/#rules/g36.mzvav.${id}`);
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
}
async function example(page: Page, name: string, result: string) {
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption(name);
  await expect(page.getByRole("status")).toContainText(result);
}
const referenceRoles = (coil: string) => [
  `${coil}_coil_entering_air_temperature_reference`,
  `${coil}_coil_leaving_air_temperature_reference`,
];

test("FC13: exact current full-cooling command is a controller binding, not physical feedback", async ({
  page,
}) => {
  await open(page, "fc13");
  const diagram = page.getByRole("img", {
    name: "Air handler signal locations",
  });
  const command = diagram.locator("#point-cooling_valve_position_command");
  await expect(command).toHaveAttribute("data-binding-kind", "controller");
  await expect(command.locator("rect")).toHaveCount(1);
  await expect(command.locator("circle,line")).toHaveCount(0);
  await expect(
    command.getByText("Cooling valve command", { exact: true }),
  ).toBeVisible();
  await expect(diagram.locator("#point-cooling_valve_position")).toHaveCount(0);
  for (const [name, result] of [
    ["strict-equality", "pass · 0 fault seconds"],
    ["command-equality", "fault · 180 fault seconds"],
    ["command-below", "pass · 0 fault seconds"],
    ["command-above-hundred", "not_assessed · 0 fault seconds"],
    ["command-negative", "not_assessed · 0 fault seconds"],
    ["no-fraction-inference", "pass · 0 fault seconds"],
    ["no-valve-error-subtraction", "pass · 0 fault seconds"],
  ])
    await example(page, name, result);
  await expect(page.locator("#supplyFanTemperatureRise")).toHaveCount(0);
});

test("FC13: native SAT history stays independent of current setpoint and cooling command", async ({
  page,
}) => {
  await open(page, "fc13");
  await example(page, "supply-mean-not-current", "fault · 60 fault seconds");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    cell(page, "input-role", "discharge_air_temperature"),
  ).toHaveText("20 °C");
  await expect(
    cell(page, "diagnostic", "averagedSupplyAirTemperature"),
  ).toHaveText("30");
  await example(page, "current-setpoint-not-mean", "pass · 0 fault seconds");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    cell(page, "input-role", "discharge_air_temperature_setpoint"),
  ).toHaveText("40 °C");
  await expect(
    cell(page, "diagnostic", "averagedSupplyAirTemperature"),
  ).toHaveText("30");
  await example(page, "current-command-not-mean", "pass · 0 fault seconds");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    cell(page, "input-role", "cooling_valve_position_command"),
  ).toHaveText("98 %");
  await expect(
    cell(page, "diagnostic", "averagedSupplyAirTemperature"),
  ).toHaveText("30");
  await example(
    page,
    "eligibility-breaks-confirmation",
    "pass · 0 fault seconds",
  );
  await page.getByLabel("Inspect sample").fill("1");
  await expect(page.getByText(/raw unknown · confirmed unknown/)).toBeVisible();
  await page.getByLabel("Inspect sample").fill("3");
  await expect(page.getByText(/raw true · confirmed false/)).toBeVisible();
});

test("FC14: latest published minus sign, signed equality and negative threshold remain literal", async ({
  page,
}) => {
  await open(page, "fc14");
  for (const [name, result] of [
    ["equality-state-1", "fault · 180 fault seconds"],
    ["equality-state-2", "fault · 180 fault seconds"],
    ["rss-below", "pass · 0 fault seconds"],
    ["included-fan-one-canonical-minus", "fault · 180 fault seconds"],
    ["included-fan-minus-below", "pass · 0 fault seconds"],
    ["negative-threshold-not-clamped", "fault · 180 fault seconds"],
    ["negative-threshold-equality", "fault · 180 fault seconds"],
    ["negative-threshold-below", "pass · 0 fault seconds"],
    ["signed-not-absolute", "pass · 0 fault seconds"],
  ])
    await example(page, name, result);
  await expect(page.locator(".katex-mathml annotation").first()).toContainText(
    "- \\Delta T_{sf,inc}",
  );
  for (const name of ["positive-signed-overflow", "negative-signed-overflow"]) {
    await example(page, name, "not_assessed · 0 fault seconds");
    await page.getByLabel("Inspect sample").fill("1");
    await expect(
      page.getByText(/raw unknown · confirmed unknown/),
    ).toBeVisible();
  }
});

test("FC15: signed plus fan correction and inclusive equality cover all supported states", async ({
  page,
}) => {
  await open(page, "fc15");
  for (const state of [2, 3, 4])
    await example(page, `equality-state-${state}`, "fault · 180 fault seconds");
  for (const [name, result] of [
    ["included-fan-one-positive", "fault · 180 fault seconds"],
    ["included-fan-one-below", "pass · 0 fault seconds"],
    ["signed-not-absolute", "pass · 0 fault seconds"],
    ["zero-errors-fan-equality", "fault · 180 fault seconds"],
    ["supported-transitions-preserve-streak", "fault · 60 fault seconds"],
  ])
    await example(page, name, result);
  await page.getByLabel("Inspect sample").fill("2");
  await expect(page.getByText(/raw true · confirmed true/)).toBeVisible();
  await expect(page.locator(".katex-mathml annotation").first()).toContainText(
    "+ \\Delta T_{sf,inc}",
  );
});

for (const [
  id,
  coil,
  prefix,
  enteringCurrent,
  enteringMean,
  leavingCurrent,
  leavingMean,
] of [
  ["fc14", "cooling", "Cooling", "20 °C", "26 °C", "26 °C", "20 °C"],
  ["fc15", "heating", "Heating", "26 °C", "20 °C", "20 °C", "26 °C"],
]) {
  test(`${id}: qualified reference badges assert no exact ports, mounting lines or MAT/SAT fallback`, async ({
    page,
  }) => {
    await open(page, id);
    const diagram = page.getByRole("img", {
      name: "Air handler signal locations",
    });
    const panelGap = await diagram.evaluate((svg) => {
      const panel = svg.querySelector(
        'g[aria-label^="Qualified reference bindings"] rect',
      )!;
      const state = svg.querySelector("#point-operating_state text")!;
      return (
        panel.getBoundingClientRect().top - state.getBoundingClientRect().bottom
      );
    });
    expect(panelGap).toBeGreaterThan(0);
    for (const role of referenceRoles(coil)) {
      const point = diagram.locator(`#point-${role}`);
      await expect(point).toHaveAttribute("data-binding-kind", "reference");
      await expect(point.locator("rect")).toHaveCount(1);
      await expect(point.locator("line,circle")).toHaveCount(0);
      await expect(point.getByText("REF", { exact: true })).toBeVisible();
      await expect(point.locator("title")).toContainText(
        "not an asserted exact port",
      );
    }
    for (const role of [
      "mixed_air_temperature",
      "discharge_air_temperature",
      `${coil}_coil_inlet_air_temperature`,
      `${coil}_coil_outlet_air_temperature`,
    ]) {
      await expect(diagram.locator(`#point-${role}`)).toHaveCount(0);
      await expect(
        table(page).locator(`[data-input-role="${role}"]`),
      ).toHaveCount(0);
    }
    await expect(
      page.getByText(/REF badges denote qualified AIR reference stations/),
    ).toBeVisible();
    await expect(
      page.getByText(
        /Included fan rise applies only when that fan lies between the declared stations/,
      ),
    ).toBeVisible();
    await expect(page.locator("#includedFanTemperatureRise")).toHaveValue("0");
    const violations = (
      await new AxeBuilder({ page }).analyze()
    ).violations.filter((item) =>
      ["serious", "critical"].includes(item.impact || ""),
    );
    expect(violations).toEqual([]);
  });
  test(`${id}: both native reference means retain their own past observations`, async ({
    page,
  }) => {
    await open(page, id);
    for (const [side, current, mean] of [
      ["entering", enteringCurrent, enteringMean],
      ["leaving", leavingCurrent, leavingMean],
    ]) {
      await example(
        page,
        `${side}-mean-not-current`,
        "fault · 60 fault seconds",
      );
      await page.getByLabel("Inspect sample").fill("1");
      const role = `${coil}_coil_${side}_air_temperature_reference`;
      const diagnostic = `averaged${prefix}Coil${side === "entering" ? "Entering" : "Leaving"}AirTemperatureReference`;
      await expect(cell(page, "input-role", role)).toHaveText(current);
      await expect(cell(page, "diagnostic", diagnostic)).toHaveText(mean);
      await expect(
        table(page).locator(`[data-diagnostic="${diagnostic}"]`),
      ).toHaveAttribute("data-operand-role", role);
      await expect(
        table(page).locator(`[data-diagnostic="${diagnostic}"]`),
      ).toHaveAttribute("data-diagnostic-unit", "°C");
      await page.getByLabel("Inspect sample").fill("2");
      await expect(page.getByText(/raw false · confirmed false/)).toBeVisible();
    }
  });
}

for (const id of ["fc13", "fc14", "fc15"]) {
  test(`${id}: mobile bindings and logic remain readable with bounded keyboard panning`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await open(page, id);
    for (const name of [
      "Air handler diagram viewer",
      "Rule expression diagram viewer",
    ]) {
      const viewer = page.getByRole("region", { name, exact: true });
      const geometry = await viewer.evaluate((element) => {
        const svg = element.querySelector("svg")!;
        const text = svg.querySelector("text")!;
        return {
          font:
            (parseFloat(getComputedStyle(text).fontSize) *
              svg.getBoundingClientRect().width) /
            svg.viewBox.baseVal.width,
          content: element.scrollWidth,
          width: element.clientWidth,
        };
      });
      expect(geometry.font).toBeGreaterThanOrEqual(12);
      expect(geometry.content).toBeGreaterThan(geometry.width);
      for (
        let i = 0;
        i < 85 &&
        !(await viewer.evaluate(
          (element) => element === document.activeElement,
        ));
        i++
      )
        await page.keyboard.press("Tab");
      await expect(viewer).toBeFocused();
      await page.keyboard.press("ArrowRight");
      await expect
        .poll(() => viewer.evaluate((element) => element.scrollLeft))
        .toBeGreaterThan(0);
    }
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
    expect(errors).toEqual([]);
  });
}
