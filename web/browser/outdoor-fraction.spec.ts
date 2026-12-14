import { test, expect } from "@playwright/test";

const id = "g36.mzvav.fc06";
const diagnostics = [
  "temperatureSeparation",
  "estimatedOutdoorAirFraction",
  "minimumOutdoorAirFraction",
  "inputEligibility",
];

test("FC06: separate eligibility and honest controller/total-flow context", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`/#rules/${id}`);
  await expect(
    page.getByRole("heading", { name: "Input eligibility", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByText(/False or unknown eligibility means unassessed/),
  ).toBeVisible();
  const eligibility = page.getByRole("region", {
    name: "Input eligibility",
    exact: true,
  });
  await expect(
    eligibility.getByRole("img", { name: /Input eligibility graph/ }),
  ).toBeVisible();
  await expect(eligibility.locator(".katex")).toHaveCount(1);
  await expect(page.locator(".katex-error")).toHaveCount(0);
  const viewer = page.getByRole("region", {
    name: "Air handler diagram viewer",
    exact: true,
  });
  for (const role of [
    "active_minimum_outdoor_air_volume_flow_rate_setpoint",
    "air_handling_unit_total_air_volume_flow_rate",
  ]) {
    const point = viewer.locator(`#point-${role}`);
    await expect(point.locator("circle")).toHaveCount(1);
    await expect(point.locator("line")).toHaveCount(0);
  }
  await expect(
    page.getByText(/Active minimum flow is a controller binding/),
  ).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
});

test("FC06: actual worker uses current temperatures and preserves unclamped fraction units", async ({
  page,
}) => {
  await page.goto(`/#rules/${id}`);
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  const table = page.getByRole("table", {
    name: "Actual inputs and processed operands at the selected sample",
  });
  await select.selectOption("current-return-not-mean");
  await page.getByLabel("Inspect sample").fill("1");
  await expect(
    table
      .locator('[data-input-role="return_air_temperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("30 °C");
  await expect(
    table
      .locator('[data-diagnostic="averagedReturnAirTemperature"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("20");
  for (const [name, value, unit] of [
    ["temperatureSeparation", "10 K", "K"],
    ["estimatedOutdoorAirFraction", "75 %", "%"],
    ["minimumOutdoorAirFraction", "20 %", "%"],
    ["inputEligibility", "1", "1"],
  ]) {
    const row = table.locator(`[data-diagnostic="${name}"]`);
    await expect(row).toHaveAttribute("data-diagnostic-unit", unit);
    await expect(row.getByRole("cell").nth(1)).toHaveText(value);
  }
  await page
    .getByRole("combobox", { name: "Units", exact: true })
    .selectOption("Imperial");
  await expect(
    table
      .locator(
        '[data-input-role="active_minimum_outdoor_air_volume_flow_rate_setpoint"]',
      )
      .getByRole("cell")
      .nth(1),
  ).toHaveText("423.8 cfm");
  await expect(
    table
      .locator(
        '[data-input-role="air_handling_unit_total_air_volume_flow_rate"]',
      )
      .getByRole("cell")
      .nth(1),
  ).toHaveText("2118.9 cfm");
  await expect(
    table
      .locator('[data-diagnostic="estimatedOutdoorAirFraction"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("75 %");
  await select.selectOption("above-hundred-estimate-unclamped");
  await expect(
    table
      .locator('[data-diagnostic="estimatedOutdoorAirFraction"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("120 %");
});

test("FC06: false eligibility remains unknown assessment; unsupported state withholds extras", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(`/#rules/${id}`);
  await expect(page.getByRole("status")).toContainText("60 fault seconds");
  const select = page.getByRole("combobox", { name: "Example", exact: true });
  const table = page.getByRole("table", {
    name: "Actual inputs and processed operands at the selected sample",
  });
  await select.selectOption("zero-total-flow");
  await expect(page.getByRole("status")).toContainText(
    "not_assessed · 0 fault seconds",
  );
  await expect(
    table
      .locator('[data-diagnostic="inputEligibility"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("0");
  await expect(
    table
      .locator('[data-diagnostic="estimatedOutdoorAirFraction"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("60 %");
  await expect(
    table
      .locator('[data-diagnostic="minimumOutdoorAirFraction"]')
      .getByRole("cell")
      .nth(1),
  ).toHaveText("unknown / window warmup");
  await select.selectOption("unsupported-state-2");
  await expect(page.getByRole("status")).toContainText(
    "not_applicable · 0 fault seconds",
  );
  for (const name of diagnostics)
    await expect(
      table.locator(`[data-diagnostic="${name}"]`).getByRole("cell").nth(1),
    ).toHaveText("unknown / window warmup");
  expect(errors).toEqual([]);
});

test("FC06: mobile staged logic retains readable labels and keyboard panning", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`/#rules/${id}`);
  const viewer = page.getByRole("region", {
    name: "Input eligibility diagram viewer",
    exact: true,
  });
  await expect(viewer).toBeVisible();
  const fullLabel = "return_air_temperature [processed]";
  const label = viewer.locator(`text[aria-label="${fullLabel}"]`).first();
  await expect(label).toHaveAccessibleName(fullLabel);
  await expect(label.locator("..").locator("title")).toHaveText(fullLabel);
  const geometry = await viewer.evaluate((element) => {
    const svg = element.querySelector("svg")!;
    const labels = [...svg.querySelectorAll("text")];
    const fits = [...svg.querySelectorAll("g")].every((group) => {
      const rect = group.querySelector("rect")!.getBBox();
      return [...group.querySelectorAll("tspan")].every((span) => {
        const box = span.getBBox();
        return (
          box.x >= rect.x &&
          box.x + box.width <= rect.x + rect.width &&
          box.y >= rect.y &&
          box.y + box.height <= rect.y + rect.height
        );
      });
    });
    return {
      minimumFont: Math.min(
        ...labels.map(
          (label) =>
            (parseFloat(getComputedStyle(label).fontSize) *
              svg.getBoundingClientRect().width) /
            svg.viewBox.baseVal.width,
        ),
      ),
      width: element.clientWidth,
      largestBox: Math.max(
        ...[...svg.querySelectorAll("rect")].map(
          (rect) => rect.getBBox().width,
        ),
      ),
      contentWidth: element.scrollWidth,
      height: element.clientHeight,
      page: document.documentElement.scrollWidth,
      fits,
    };
  });
  expect(geometry.minimumFont).toBeGreaterThanOrEqual(12);
  expect(geometry.contentWidth).toBeGreaterThan(geometry.width);
  expect(geometry.largestBox).toBeLessThanOrEqual(geometry.width);
  expect(geometry.height).toBeLessThanOrEqual(720);
  expect(geometry.fits).toBe(true);
  expect(geometry.page).toBeLessThanOrEqual(390);
  for (
    let index = 0;
    index < 80 &&
    !(await viewer.evaluate((element) => element === document.activeElement));
    index++
  )
    await page.keyboard.press("Tab");
  await expect(viewer).toBeFocused();
  await page.keyboard.press("ArrowRight");
  await expect
    .poll(() => viewer.evaluate((element) => element.scrollLeft))
    .toBeGreaterThan(0);
  await expect(page.locator("#eligibility-pan-instructions")).toContainText(
    "arrow keys to pan",
  );
  const alternative = viewer.locator("..").locator("details");
  await alternative.locator("summary").click();
  await expect(
    alternative.getByText(fullLabel, { exact: false }),
  ).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
});
