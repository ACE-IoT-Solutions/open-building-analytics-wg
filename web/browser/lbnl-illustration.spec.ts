import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";

test("paired illustration retains literal source clock, values and raw downloads", async ({
  page,
}) => {
  const urls: string[] = [];
  page.on("request", (request) => urls.push(request.url()));
  await page.goto("/#rules/g36.mzvav.fc13");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  expect(urls.filter((url) => url.includes("/datasets/"))).toEqual([]);
  await page
    .getByText("Explore a published LBNL stuck-valve illustration", {
      exact: true,
    })
    .click();
  const illustration = page.locator(".dataset-illustration");
  await expect(illustration.getByRole("table")).toBeVisible();
  await expect(illustration).toContainText("no complete FC13 assessment");
  await expect(illustration).toContainText("2018-07-05 06:01:00");
  await expect(illustration).toContainText("UTC offset unknown");
  const table = illustration.getByRole("table");
  await expect(
    table.getByRole("row", { name: /^Cooling command/ }),
  ).toContainText("100.00%");
  await expect(
    table.getByRole("row", { name: /^Valve position/ }),
  ).toContainText("25.00%");
  await expect(
    table.getByRole("row", { name: /^Supply temperature/ }),
  ).toContainText("28.82 °C");
  const charts = illustration.locator("svg");
  await expect(charts).toHaveCount(2);
  for (const chart of await charts.all()) {
    await expect(chart.locator("path")).toHaveCount(3);
    for (const path of await chart.locator("path").all()) {
      const d = await path.getAttribute("d");
      expect(d).not.toMatch(/NaN|Infinity/);
      expect(d?.match(/[ML]/g)).toHaveLength(240);
    }
  }
  const slider = illustration.getByRole("slider", {
    name: "Illustration sample",
  });
  await slider.focus();
  await page.keyboard.press("End");
  await expect(slider).toHaveValue("239");
  await expect(illustration).toContainText(
    "2018-07-05 10:00:00 · 239 elapsed minutes",
  );
  await page
    .getByRole("combobox", { name: "Units", exact: true })
    .selectOption("Imperial");
  await expect(charts.first()).toHaveAttribute("aria-label", /°F/);
  await expect(
    table.getByRole("row", { name: /^Supply target/ }),
  ).toContainText("55.18 °F");
  const downloadEvent = page.waitForEvent("download");
  await illustration
    .getByRole("link", { name: "fault-raw-source-slice.csv", exact: true })
    .click();
  const download = await downloadEvent;
  expect(readFileSync((await download.path())!)).toEqual(
    readFileSync("public/datasets/lbnl-sdahu/fault-raw-source-slice.csv"),
  );
  const scan = await new AxeBuilder({ page }).analyze();
  expect(
    scan.violations.filter((item) =>
      ["serious", "critical"].includes(item.impact ?? ""),
    ),
  ).toEqual([]);
  expect(
    urls.filter(
      (url) =>
        !url.startsWith(new URL(page.url()).origin + "/") &&
        !url.startsWith("blob:"),
    ),
  ).toEqual([]);
});

test("mobile illustration pans by keyboard in both themes without document overflow", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const theme of ["dark", "light"]) {
    await page.goto("about:blank");
    await page.goto("/#rules/g36.mzvav.fc13");
    await page
      .getByRole("combobox", { name: "Theme", exact: true })
      .selectOption(theme);
    await page
      .getByText("Explore a published LBNL stuck-valve illustration", {
        exact: true,
      })
      .click();
    const viewer = page.getByRole("region", {
      name: "Supply temperature and target chart viewer",
      exact: true,
    });
    await expect(viewer).toBeVisible();
    await viewer.focus();
    await page.keyboard.press("ArrowRight");
    await expect
      .poll(() => viewer.evaluate((element) => element.scrollLeft))
      .toBeGreaterThan(0);
    const tableViewer = page.getByRole("region", {
      name: "Illustration source observations table",
      exact: true,
    });
    await tableViewer.focus();
    await page.keyboard.press("ArrowRight");
    await expect
      .poll(() => tableViewer.evaluate((element) => element.scrollLeft))
      .toBeGreaterThan(0);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  }
});

test("unavailable illustration data produces an explicit error", async ({
  page,
}) => {
  await page.route(
    "**/datasets/lbnl-sdahu/fault-plot-observations.csv",
    (route) => route.fulfill({ status: 404, body: "missing" }),
  );
  await page.goto("/#rules/g36.mzvav.fc13");
  await page
    .getByText("Explore a published LBNL stuck-valve illustration", {
      exact: true,
    })
    .click();
  await expect(
    page.locator(".dataset-illustration [role=alert]"),
  ).toContainText("Illustration data unavailable (404)");
  await expect(page.locator(".dataset-illustration svg")).toHaveCount(0);
});
