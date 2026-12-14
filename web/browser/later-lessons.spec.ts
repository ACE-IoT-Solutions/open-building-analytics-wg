import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("terminal illustration is readable, keyboard pannable and explicitly not VPACC", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#learn/terminal-units");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Terminal units: from a control loop to evidence",
  );
  const region = page.getByRole("region", {
    name: "Original illustrative process-error band, not a VPACC implementation",
  });
  expect(
    await region
      .locator("svg")
      .evaluate((node) => node.getBoundingClientRect().width),
  ).toBeGreaterThanOrEqual(720);
  expect(
    await region
      .locator("text")
      .first()
      .evaluate((node) => Number.parseFloat(getComputedStyle(node).fontSize)),
  ).toBeGreaterThanOrEqual(12);
  await region.focus();
  await page.keyboard.press("ArrowRight");
  await expect
    .poll(() => region.evaluate((node) => node.scrollLeft))
    .toBeGreaterThan(0);
  await page.getByText("Figure data as text", { exact: true }).click();
  await expect(page.getByRole("table")).toContainText("0.05");
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await expect(page.locator(".lesson-demo")).toContainText(
    "Transfer exercise only",
  );
  const audit = await new AxeBuilder({ page }).analyze();
  expect(
    audit.violations.filter((item) =>
      ["serious", "critical"].includes(item.impact ?? ""),
    ),
  ).toEqual([]);
});

test("plant transfer and synthetic evaluation retain their limits", async ({
  page,
}) => {
  await page.goto("/#learn/plants");
  await expect(page.locator(".lesson-demo")).toContainText(
    "No chiller, boiler, tower or pump diagnosis",
  );
  await expect(
    page.getByRole("img", { name: /Chilled-water loads/ }),
  ).toBeVisible();
  await page.goto("/#learn/tuning-quality");
  const reasoning = page.getByRole("complementary", {
    name: "Worked reasoning",
  });
  await expect(reasoning).toContainText("4/5 = 80%");
  await expect(reasoning).toContainText("4/6 ≈ 66.7%");
  await expect(reasoning).toContainText("synthetic");
  await expect(
    page.getByRole("link", { name: "inspect the current conformance matrix" }),
  ).toHaveAttribute("href", "#conformance");
});

test("tuning exploration changes an actual native boundary outcome", async ({
  page,
}) => {
  await page.goto("/#learn/tuning-quality/tuning-quality-tradeoffs");
  await page.getByRole("button", { name: "Open live example" }).click();
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption("boundary-pressure");
  const status = page.locator(".lesson-demo [role=status]");
  await expect(status).toContainText("pass · 0 fault seconds");
  // The independent card boundary is 225 < 250 - 25 (false).
  // Moving the allowance to 24 gives 225 < 226 (true); 120 s confirmation
  // leaves the final 60 s interval confirmed in this frozen four-row example.
  await page.locator("#pressureError").focus();
  await page.keyboard.press("ArrowLeft");
  await expect(status).toContainText("fault · 60 fault seconds");
  await page.keyboard.press("ArrowRight");
  await expect(status).toContainText("pass · 0 fault seconds");
});
