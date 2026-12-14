import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

function fixture() {
  const card = JSON.parse(
    readFileSync(
      resolve("src/data/generated/rule-g36.mzvav.fc10.json"),
      "utf8",
    ),
  );
  // Display-only asset copies: MAT varies, OAT0, state3/proof1/old mode;
  // |MAT-OAT|>sqrt(3²+4²). No implementation generates these expectations.
  const make = (id: string, values: string[]) => ({
    case: {
      id,
      title: id,
      kind: values.length ? "boundary" : "missing",
      params: {
        mixedAirSmoothingSeconds: 0,
        outdoorAirSmoothingSeconds: 0,
        confirmationSeconds: 0,
        mixedAirError: 3,
        outdoorAirError: 4,
      },
      pollSeconds: 60,
      basis: {
        kind: "hand-derived",
        source: "oba-original",
        derivation:
          "Three samples60s apart: first faults for60s, middle healthy for60s, last has no forward time. Empty input has no data.",
      },
      tolerance: { absoluteSeconds: 0 },
    },
    input: values.map((value, i) => ({
      timestamp_utc: [
        "2026-01-01T00:00:00Z",
        "2026-01-01T00:01:00Z",
        "2026-01-01T00:02:00Z",
      ][i],
      mixed_air_temperature: value,
      outdoor_air_temperature_reference: "0",
      operating_state: "3",
      supply_fan_operating_status: "1",
      zone_group_mode_last_changed_at: "0",
    })),
    expected: values.length
      ? {
          raw: [true, false, true],
          confirmed: [true, false, true],
          summary: {
            status: "fault",
            reason: null,
            activeSeconds: 120,
            coveredSeconds: 120,
            faultSeconds: 60,
          },
        }
      : {
          raw: [],
          confirmed: [],
          summary: {
            status: "not_assessed",
            reason: "no_data",
            activeSeconds: 0,
            coveredSeconds: 0,
            faultSeconds: 0,
          },
        },
  });
  card.workedExample = "ordinary-range";
  card.vectors = [
    make("ordinary-range", ["-10", "0", "10"]),
    make("extreme-range", ["-1e308", "0", "1e308"]),
    make("empty-display", []),
  ];
  return card;
}

test.beforeEach(async ({ page }) => {
  const card = fixture();
  await page.route(/\/assets\/rule-g36\.mzvav\.fc10-[^/]+\.js$/, (route) =>
    route.fulfill({
      contentType: "application/javascript",
      body: `export default ${JSON.stringify(card)};`,
    }),
  );
});

test("ordinary and extreme finite chart ranges retain identical finite normalized geometry", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/#rules/g36.mzvav.fc10");
  const chart = page.getByRole("img", {
    name: /held-forward trend and raw and confirmed fault bands/,
  });
  const signal = chart.locator('path[stroke="var(--oba-brand-orange)"]');
  await expect(page.getByRole("status")).toContainText(
    "fault · 60 fault seconds",
  );
  await expect(signal).toHaveAttribute("d", "M80,165 H425 V100 H770 V35");
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption("extreme-range");
  await expect(signal).toHaveAttribute("d", "M80,165 H425 V100 H770 V35");
  await page.getByLabel("Inspect sample").fill("2");
  await expect(
    page
      .getByRole("table", {
        name: "Actual inputs and processed operands at the selected sample",
      })
      .locator('[data-input-role="mixed_air_temperature"]'),
  ).toContainText("1e308");
  await expect(page.getByRole("status")).toContainText(
    "fault · 60 fault seconds",
  );
  expect(
    await chart
      .locator("path")
      .evaluateAll((paths) =>
        paths.every(
          (path) => !/NaN|Infinity/.test(path.getAttribute("d") || ""),
        ),
      ),
  ).toBe(true);
  expect(errors).toEqual([]);
});

test("empty example preserves native no-data assessment without fabricated chart or sample", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc10");
  await expect(page.getByRole("status")).toContainText(
    "fault · 60 fault seconds",
  );
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption("empty-display");
  await expect(page.getByRole("status")).toContainText(
    "not_assessed · 0 fault seconds",
  );
  await expect(
    page.getByText("Assessment reason: no data.", { exact: false }),
  ).toBeVisible();
  await expect(
    page.getByText("No observations in this example."),
  ).toBeVisible();
  await expect(page.getByLabel("Inspect sample")).toHaveCount(0);
  await expect(page.getByLabel("Trend signal")).toHaveCount(0);
  await expect(
    page.getByRole("img", { name: /held-forward trend/ }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("table", {
      name: "Actual inputs and processed operands at the selected sample",
    }),
  ).toHaveCount(0);
  await expect(page.getByText(/raw false · confirmed false/)).toHaveCount(0);
});
