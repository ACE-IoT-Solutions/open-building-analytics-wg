import { readFileSync } from "node:fs";
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (let number = 1; number <= 15; number++) {
  const suffix = String(number).padStart(2, "0");
  const card = JSON.parse(
    readFileSync(`../rules/g36.mzvav/fc${suffix}/card.yaml`, "utf8"),
  );
  test(`${card.id}: every required binding has a labelled diagram anchor`, async ({
    page,
  }) => {
    await page.goto(`/#rules/${card.id}`);
    const diagram = page.getByRole("img", {
      name: "Air handler signal locations",
    });
    await expect(diagram).toBeVisible();
    const caption = diagram.locator("..").locator("..").locator("figcaption");
    await expect(caption).not.toContainText("keys.The");
    if (number === 6) await expect(caption).toContainText("keys. The outdoor");
    for (const role of card.roles.required) {
      const anchor = diagram.locator(`#point-${role.name}`);
      await expect(anchor).toHaveCount(1);
      await expect(anchor.locator("text").last()).toBeVisible();
    }
    const mode = diagram.locator("#point-zone_group_mode_last_changed_at");
    await expect(mode).toHaveAttribute("data-binding-kind", "controller");
    await expect(mode.locator("rect")).toHaveCount(1);
    await expect(mode.locator("line")).toHaveCount(0);
    await expect(diagram.locator("#ahu-description")).toContainText(
      "caller-supplied controller metadata",
    );
    await expect(
      page.getByText(/The mode-change time must cover all/),
    ).toBeVisible();
    await page
      .getByText("Worked-example derivation and notes", { exact: true })
      .click();
    await expect(
      page.getByText("Current availability:", { exact: false }),
    ).toBeVisible();
    for (const width of [1280, 390]) {
      await page.setViewportSize({ width, height: 900 });
      await expect(diagram).toBeVisible();
      const caption = diagram.locator("..").locator("..").locator("figcaption");
      await expect(caption).not.toContainText("keys.The");
      if (number === 6)
        await expect(caption).toContainText("keys. The outdoor");
      const layout = await page.evaluate(() => ({
        viewport: document.documentElement.clientWidth,
        body: document.documentElement.scrollWidth,
      }));
      expect(layout.body).toBeLessThanOrEqual(layout.viewport + 1);
      const results = await new AxeBuilder({ page })
        .include("article")
        .analyze();
      expect(
        results.violations.filter(
          (item) => item.impact === "serious" || item.impact === "critical",
        ),
      ).toEqual([]);
      if (width === 390) {
        const viewer = page.getByRole("region", {
          name: "Air handler diagram viewer",
        });
        await viewer.focus();
        await viewer.press("ArrowRight");
        await expect
          .poll(() => viewer.evaluate((element) => element.scrollLeft))
          .toBeGreaterThan(0);
      }
      if ([1, 6, 14].includes(number)) {
        await diagram.locator("xpath=ancestor::figure").screenshot({
          path: `../docs/evidence/canonical-page-acceptance/_generated/fc${suffix}-${width}.png`,
        });
      }
    }
  });
}
