import { test, expect } from "@playwright/test";
import type { Catalog } from "../src/lib/catalog";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
const mapping = JSON.parse(
  readFileSync(
    new URL("../src/data/economizer-requirements.json", import.meta.url),
    "utf8",
  ),
);

for (const theme of ["dark", "light"]) {
  test(`economizer mapping ${theme}: categories, evidence, links and readable layouts`, async ({
    page,
    request,
  }, testInfo) => {
    const catalog: Catalog = await (await request.get("/rules.json")).json();
    const errors: string[] = [];
    const workers: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("worker", (worker) => workers.push(worker.url()));
    await page.addInitScript(
      (value) => localStorage.setItem("oba-theme", value),
      theme,
    );
    await page.goto("/#requirements/economizer");
    const article = page.locator("main article");
    await expect(article.getByRole("heading", { level: 1 })).toHaveText(
      mapping.title,
    );
    await expect(article).toContainText(
      "verified implementation cell describes its test evidence",
    );
    await expect(article).toContainText(mapping.scope);
    await expect(article).toContainText(mapping.sourceReview);
    await expect(article).toContainText(mapping.ieccStatus);
    await expect(article.locator("section")).toHaveCount(5);
    for (const category of mapping.categories) {
      const section = article.locator("section").filter({
        has: page.getByRole("heading", { name: category.title, exact: true }),
      });
      await expect(section).toContainText(category.coverage);
      await expect(section).toContainText(category.limits);
      for (const id of category.relatedRules) {
        await expect(
          section.getByRole("link", { name: id, exact: true }),
        ).toHaveAttribute("href", `#rules/${id}`);
        const rule = catalog.rules.find((item) => item.id === id)!;
        expect(rule).toBeDefined();
        const row = section.getByRole("listitem").filter({
          has: page.getByRole("link", { name: id, exact: true }),
        });
        for (const [language, evidence] of Object.entries(rule.verification))
          await expect(row).toContainText(
            `${language}: ${evidence.status.replaceAll("_", " ")}`,
          );
      }
    }
    await expect(
      article.getByRole("link", { name: mapping.locator }),
    ).toHaveAttribute("href", mapping.sourceUrl);
    for (const layout of ["desktop", "390px", "200-percent-text"]) {
      await page.setViewportSize({
        width: layout === "390px" ? 390 : 1280,
        height: 900,
      });
      await page.evaluate(
        (large) =>
          (document.documentElement.style.fontSize = large ? "200%" : ""),
        layout === "200-percent-text",
      );
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= window.innerWidth,
        ),
      ).toBe(true);
      await expect(
        article.getByRole("heading", { name: "Damper response", exact: true }),
      ).toBeVisible();
      const violations = (await new AxeBuilder({ page }).analyze()).violations;
      expect(violations).toEqual([]);
      await page.screenshot({
        path: testInfo.outputPath(`${theme}-${layout}.png`),
        fullPage: true,
      });
    }
    expect(errors).toEqual([]);
    expect(workers).toEqual([]);
  });
}
