import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const id of ["g36.mzvav.fc01", "g36.mzvav.fc04", "oba.sensor.flatline"]) {
  test(`${id}: deep link and Rust worker`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`/#rules/${id}`);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.getByRole("status")).toContainText("fault seconds");
    await expect(page.getByRole("alert")).toHaveCount(0);
    const violations = (
      await new AxeBuilder({ page }).analyze()
    ).violations.filter((item) =>
      ["serious", "critical"].includes(item.impact || ""),
    );
    expect(violations).toEqual([]);
    expect(errors).toEqual([]);
    await page.getByLabel("Theme").selectOption("light");
    const lightViolations = (
      await new AxeBuilder({ page }).analyze()
    ).violations.filter((item) =>
      ["serious", "critical"].includes(item.impact || ""),
    );
    expect(lightViolations).toEqual([]);
  });
}
test("no third-party requests during local example evaluation", async ({
  page,
  baseURL,
}) => {
  if (!baseURL) throw new Error("Privacy check requires an explicit baseURL");
  const localOrigin = new URL(baseURL).origin;
  const external: string[] = [];
  page.on("request", (request) => {
    if (
      !request.url().startsWith("data:") &&
      new URL(request.url()).origin !== localOrigin
    )
      external.push(request.url());
  });
  await page.goto("/#rules/g36.mzvav.fc01");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  await page.locator("#pressureError").fill("0");
  await expect(page.getByRole("alert")).toHaveCount(0);
  expect(external).toEqual([]);
});
