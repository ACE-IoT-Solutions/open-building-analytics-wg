import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
import type { Catalog } from "../src/lib/catalog";

const B = "https://brickschema.org/schema/Brick#";
const N = "urn:oba:ontology:draft:equipment:";
const G = "http://data.ashrae.org/standard223/1.0/extensions/g36#";
const S = "http://data.ashrae.org/standard223#";

test("Brick point classes join AIRCx cohorts with other families without renaming inputs", async ({
  page,
  request,
}) => {
  await page.goto("/#rules");
  const points = page.getByLabel("Point requirement", { exact: true });
  await expect(
    points.locator('option[value="aircx_supply_air_temperature_cohort"]'),
  ).toHaveCount(0);
  await points.selectOption(B + "Supply_Air_Temperature_Sensor");
  await page
    .getByText("About Supply Air Temperature Sensor", { exact: true })
    .click();
  await expect(page.locator(".point-scope code")).toHaveText(
    B + "Supply_Air_Temperature_Sensor",
  );
  await expect(page.locator(".point-scope")).toContainText(
    "aircx_supply_air_temperature_cohort",
  );
  for (const id of ["aircx.air.high-sat", "apar.r25", "g36.mzvav.fc05"])
    await expect(
      page
        .locator(".catalog-cards article")
        .filter({ has: page.locator(`code:text-is("${id}")`) }),
    ).toBeVisible();
  await expect(
    page
      .locator(".catalog-cards article")
      .filter({ has: page.locator('code:text-is("vpacc.airflow")') }),
  ).toHaveCount(0);
  const graph = await request.get("/input-requirements.ttl");
  expect(graph.ok()).toBe(true);
  expect(await graph.text()).toContain("Supply_Air_Temperature_Sensor");
});

test("canonical AHU discovery joins aliases and types while preserving source definitions", async ({
  page,
  request,
}) => {
  await page.goto("/#rules");
  const equipment = page.getByLabel("Equipment", { exact: true });
  await expect(equipment.locator('option[value="ahu"]')).toHaveCount(0);
  await expect(
    equipment.locator('option[value="air-handling-unit"]'),
  ).toHaveCount(0);
  const values = await equipment
    .locator("option")
    .evaluateAll((options) =>
      options.map((option) => (option as HTMLOptionElement).value),
    );
  expect(new Set(values).size).toBe(values.length);
  await equipment.selectOption(B + "Air_Handling_Unit");
  await expect(page.locator(".catalog-cards article")).toHaveCount(106);
  for (const id of [
    "openfdd.sched-1",
    "aircx.air.high-duct-pressure",
    "apar.r01",
    "g36.mzvav.fc01",
    "g36.szvav.fc02",
  ])
    await expect(page.locator(`[data-rule-id="${id}"]`)).toBeVisible();
  await expect(page.locator('[data-rule-id="g36.fcu.fc01"]')).toHaveCount(0);
  await page
    .getByText("About Air handling unit (AHU)", { exact: true })
    .click();
  await expect(page.locator(".equipment-scope")).toContainText(
    "Source names: ahu, air-handling-unit",
  );
  for (const id of ["openfdd.sched-1", "apar.r01"]) {
    const body = await (await request.get(`/rules/${id}.json`)).text();
    const [family, slug] = id.split(/\.(?=[^.]+$)/);
    expect(body).toBe(
      readFileSync(
        new URL(`../../rules/${family}/${slug}/card.yaml`, import.meta.url),
        "utf8",
      ),
    );
  }
  expect((await request.get("/equipment.ttl")).status()).toBe(200);
});

test("specific equipment includes generic parents and excludes siblings", async ({
  page,
}) => {
  await page.goto("/#rules");
  await page
    .getByLabel("Equipment", { exact: true })
    .selectOption(G + "SingleZoneVAVAirHandlingUnit");
  await expect(page.locator(".catalog-cards article")).toHaveCount(63);
  await expect(page.locator('[data-rule-id="g36.szvav.fc02"]')).toBeVisible();
  await expect(page.locator('[data-rule-id="openfdd.sched-1"]')).toBeVisible();
  await expect(page.locator('[data-rule-id="g36.mzvav.fc01"]')).toHaveCount(0);
  await expect(page.locator('[data-rule-id="apar.r01"]')).toHaveCount(0);
});

test("heat pump aliases combine while opaque zone scopes stay separate", async ({
  page,
  request,
}) => {
  const catalog = (await (await request.get("/rules.json")).json()) as Catalog;
  expect(catalog.schemaVersion).toBe("1.1.0");
  await page.goto("/#rules");
  const equipment = page.getByLabel("Equipment", { exact: true });
  await equipment.selectOption(S + "HeatPump");
  await expect(page.locator(".catalog-cards article")).toHaveCount(8);
  await expect(
    page.locator('[data-rule-id="openfdd.zone-co2-hi"]'),
  ).toBeVisible();
  await expect(
    page.locator('[data-rule-id="openfdd.short-cycle"]'),
  ).toBeVisible();
  await equipment.selectOption("https://w3id.org/rec#HVACZone");
  await expect(page.locator(".catalog-cards article")).toHaveCount(4);
  await expect(page.locator('[data-rule-id="openfdd.sched-1"]')).toHaveCount(0);
  await equipment.selectOption(N + "other_zone_scope");
  await expect(page.locator(".catalog-cards article")).toHaveCount(2);
});

test("search uses ontology aliases and reset restores all cards", async ({
  page,
}) => {
  await page.goto("/#rules");
  await page
    .getByLabel("Find a rule", { exact: true })
    .fill("air-handler-unit");
  await expect(page.locator(".catalog-cards article")).toHaveCount(106);
  await page.getByRole("button", { name: "Reset filters and columns" }).click();
  await expect(page.locator(".catalog-cards article")).toHaveCount(127);
});

test("equipment discovery is readable and keyboard accessible in both themes", async ({
  page,
}, info) => {
  await page.setViewportSize({ width: 1440, height: 1100 });
  await page.goto("/#rules");
  const equipment = page.getByLabel("Equipment", { exact: true });
  await page.getByLabel("Family", { exact: true }).focus();
  await page.keyboard.press("Tab");
  await expect(equipment).toBeFocused();
  await expect(equipment).toHaveJSProperty("tagName", "SELECT");
  await equipment.selectOption(B + "Air_Handling_Unit");
  await expect(equipment).toHaveValue(B + "Air_Handling_Unit");
  const explanation = page.getByText("About Air handling unit (AHU)", {
    exact: true,
  });
  await explanation.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator(".equipment-scope")).toHaveAttribute("open", "");
  for (const theme of ["light", "dark"]) {
    await page.getByLabel("Theme", { exact: true }).selectOption(theme);
    await page.screenshot({ path: info.outputPath(`equipment-${theme}.png`) });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await equipment.scrollIntoViewIfNeeded();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.screenshot({ path: info.outputPath("equipment-mobile.png") });
  const issues = (await new AxeBuilder({ page }).analyze()).violations.filter(
    (issue) => ["serious", "critical"].includes(issue.impact || ""),
  );
  expect(issues).toEqual([]);
});
