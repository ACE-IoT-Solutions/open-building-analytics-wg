import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const id of ["airflow", "zone-temperature", "reheat-differential"]) {
  test(`VPACC ${id} remains a read-only commissioned definition`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`/#rules/vpacc.${id}`);
    await expect(page.locator(".vpacc-definition")).toBeVisible();
    await expect(
      page.getByText("Toy calibration is explicit", { exact: false }),
    ).toBeAttached();
    await expect(page.locator(".interactive-example")).toHaveCount(0);
    await expect(page.getByRole("slider")).toHaveCount(0);
    await expect(
      page.getByText("Commissioned", { exact: false }).first(),
    ).toBeAttached();
    expect(errors).toEqual([]);
  });
}

test("CUSUM lesson selects only frozen hand presets and lazily loads qualified observations", async ({
  page,
}) => {
  const observations: string[] = [];
  page.on("request", (request) => {
    if (request.url().includes("datasets/lbnl-fpu/observations.json"))
      observations.push(request.url());
  });
  await page.goto("/#learn/cusum/cusum-hand");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "A CUSUM remembers repeated small departures",
  );
  await expect(
    page.getByText("Pre-authored hand example, not native evaluation.", {
      exact: false,
    }),
  ).toBeVisible();
  const chart = page.locator(".cusum-hand-chart");
  await expect(
    chart.getByRole("cell", { name: "Fault", exact: true }),
  ).toHaveCount(1);
  await chart
    .getByRole("button", { name: "Hand preset: upper limit 7" })
    .focus();
  await page.keyboard.press("Enter");
  await expect(
    chart.getByRole("cell", { name: "Fault", exact: true }),
  ).toHaveCount(0);
  await expect(
    chart.getByRole("cell", { name: "No CUSUM alarm", exact: true }),
  ).toHaveCount(4);
  expect(observations).toEqual([]);
  await page
    .getByText(
      "Inspect a source-pinned FPU observation crop, without a VPACC assessment",
      { exact: true },
    )
    .click();
  await expect(
    page.getByText("240 source observations", { exact: false }),
  ).toBeVisible();
  expect(observations).toHaveLength(1);
  await expect(
    page.getByRole("table", {
      name: "Selected source context; no VPACC verdict",
    }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Exact raw source crop" }),
  ).toHaveAttribute("download", "");
});

test("FPU data integrity fails closed", async ({ page }) => {
  await page.route("**/datasets/lbnl-fpu/observations.json", (route) =>
    route.fulfill({ json: [] }),
  );
  await page.goto("/#rules/vpacc.airflow");
  await page
    .getByText(
      "Explore a qualified LBNL fan-powered observation crop, without a VPACC verdict",
      { exact: true },
    )
    .click();
  await expect(page.getByRole("alert")).toContainText("integrity check failed");
  await expect(page.getByRole("slider")).toHaveCount(0);
});

for (const theme of ["light", "dark"]) {
  test(`VPACC mobile ${theme} is keyboard accessible without serious axe violations`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.emulateMedia({ colorScheme: theme as "light" | "dark" });
    await page.goto("/#learn/cusum/cusum-hand");
    await page
      .getByRole("combobox", { name: "Theme", exact: true })
      .selectOption(theme);
    await expect(page.locator(".cusum-hand-chart")).toBeVisible();
    const result = await new AxeBuilder({ page }).analyze();
    expect(
      result.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact || ""),
      ),
    ).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  });
}
