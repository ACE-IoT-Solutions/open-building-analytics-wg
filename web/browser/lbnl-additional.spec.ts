import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
const examples = [
  {
    rule: "fc06",
    id: "outdoor-damper-stuck25-minimum-demand",
    row: "Outdoor damper command",
    value: "10.00%",
    temperature: "24.97 °C",
    fahrenheit: "76.94 °F",
    clock: "2018-07-05 06:01:00",
  },
  {
    rule: "fc08",
    id: "cooling-valve-leak10",
    row: "Cooling command",
    value: "0.00%",
    temperature: "13.19 °C",
    fahrenheit: "55.75 °F",
    clock: "2018-04-25 06:01:00",
  },
  {
    rule: "fc10",
    id: "outdoor-damper-stuck25-full-command",
    row: "Outdoor damper command",
    value: "100.00%",
    temperature: "20.39 °C",
    fahrenheit: "68.70 °F",
    clock: "2018-01-02 09:14:00",
  },
  {
    rule: "fc14",
    id: "cooling-valve-leak10",
    row: "Cooling command",
    value: "0.00%",
    temperature: "13.19 °C",
    fahrenheit: "55.75 °F",
    clock: "2018-04-25 06:01:00",
  },
];
for (const example of examples) {
  test(`${example.rule} observations preserve values, clocks and exact downloads`, async ({
    page,
  }) => {
    const datasets: string[] = [];
    page.on("request", (request) => {
      if (request.url().includes("/datasets/")) datasets.push(request.url());
    });
    await page.goto(`/#rules/g36.mzvav.${example.rule}`);
    await expect(page.getByRole("status")).toContainText("fault seconds");
    expect(datasets).toEqual([]);
    await page
      .getByText("Explore a published LBNL observational illustration", {
        exact: true,
      })
      .click();
    const panel = page.locator(".dataset-illustration");
    await expect(panel.getByRole("table")).toBeVisible();
    await expect(panel).toContainText(
      `no complete ${example.rule.toUpperCase()} assessment`,
    );
    await expect(panel).toContainText(example.clock);
    await expect(panel).toContainText("UTC offset unknown");
    await expect(
      panel.getByRole("row", { name: new RegExp(`^${example.row}`) }),
    ).toContainText(example.value);
    await expect(
      panel.getByRole("row", { name: /^Supply temperature/ }),
    ).toContainText(example.temperature);
    if (example.rule === "fc06")
      await expect(panel).toContainText("No thermal ratio, flow target");
    if (example.rule === "fc14")
      await expect(panel).toContainText(
        "not qualified cooling-coil reference stations",
      );
    const charts = panel.locator("svg");
    await expect(charts).toHaveCount(2);
    await expect(charts.first().locator("path")).toHaveCount(4);
    await expect(charts.last().locator("path")).toHaveCount(3);
    for (const path of await panel.locator("svg path").all()) {
      const d = await path.getAttribute("d");
      expect(d).not.toMatch(/NaN|Infinity/);
      expect(d?.match(/[ML]/g)).toHaveLength(240);
      expect(
        await path.evaluate((node) => getComputedStyle(node).stroke),
      ).not.toBe("none");
    }
    await page
      .getByRole("combobox", { name: "Units", exact: true })
      .selectOption("Imperial");
    await expect(
      panel.getByRole("row", { name: /^Supply temperature/ }),
    ).toContainText(example.fahrenheit);
    const slider = panel.getByRole("slider", { name: "Illustration sample" });
    await slider.focus();
    await page.keyboard.press("End");
    await expect(slider).toHaveValue("239");
    await expect(panel).toContainText("239 elapsed minutes");
    for (const name of [
      "fault-raw-source-slice.csv",
      "baseline-raw-source-slice.csv",
      "fault-plot-observations.csv",
      "baseline-plot-observations.csv",
      "manifest.json",
    ]) {
      const pending = page.waitForEvent("download");
      await panel.getByRole("link", { name, exact: true }).click();
      const download = await pending;
      expect(readFileSync((await download.path())!)).toEqual(
        readFileSync(
          `public/datasets/lbnl-sdahu-extended/${example.id}/${name}`,
        ),
      );
    }
    const scan = await new AxeBuilder({ page }).analyze();
    expect(
      scan.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact ?? ""),
      ),
    ).toEqual([]);
    expect(
      datasets.every((url) =>
        url.includes(`/lbnl-sdahu-extended/${example.id}/`),
      ),
    ).toBe(true);
  });
}

test("additional illustrations pan on mobile in both themes", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const theme of ["light", "dark"]) {
    for (const example of examples) {
      await page.goto(`/#rules/g36.mzvav.${example.rule}`);
      await page
        .getByRole("combobox", { name: "Theme", exact: true })
        .selectOption(theme);
      await page
        .getByText("Explore a published LBNL observational illustration", {
          exact: true,
        })
        .click();
      const panel = page.locator(".dataset-illustration");
      await expect(panel.getByRole("table")).toBeVisible();
      for (const name of [
        "Published air temperatures chart viewer",
        "Illustration source observations table",
      ]) {
        const viewer = panel.getByRole("region", { name, exact: true });
        await viewer.focus();
        await page.keyboard.press("ArrowRight");
        await expect
          .poll(() => viewer.evaluate((node) => node.scrollLeft))
          .toBeGreaterThan(0);
      }
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
    }
  }
});

test("additional missing asset has explicit error and no invented plot", async ({
  page,
}) => {
  await page.route(
    "**/datasets/lbnl-sdahu-extended/**/fault-plot-observations.csv",
    (route) => route.fulfill({ status: 404, body: "missing" }),
  );
  await page.goto("/#rules/g36.mzvav.fc14");
  await page
    .getByText("Explore a published LBNL observational illustration", {
      exact: true,
    })
    .click();
  await expect(
    page.locator(".dataset-illustration [role=alert]"),
  ).toContainText("Illustration data unavailable (404)");
  await expect(page.locator(".dataset-illustration svg")).toHaveCount(0);
});
