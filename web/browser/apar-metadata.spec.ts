import { test, expect } from "@playwright/test";
import type { Catalog } from "../src/lib/catalog";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";

const directory = resolve("../rules/apar");
const cards = readdirSync(directory)
  .sort()
  .map((name) =>
    JSON.parse(readFileSync(resolve(directory, name, "card.yaml"), "utf8")),
  );

test("all 28 APAR draft definitions expose native Python/Rust/SQL/R/Axon and explicit remaining gaps", async ({
  page,
}) => {
  test.setTimeout(120000);
  expect(cards.map((card) => card.id)).toEqual(
    Array.from(
      { length: 28 },
      (_, index) => `apar.r${String(index + 1).padStart(2, "0")}`,
    ),
  );
  const workers: string[] = [];
  const errors: string[] = [];
  page.on("worker", (worker) => workers.push(worker.url()));
  page.on("pageerror", (error) => errors.push(error.message));
  for (const card of cards) {
    expect(card.status).toBe("draft");
    for (const [language, implementation] of Object.entries(
      card.implementations,
    ) as [string, { status: string; path: string | null }][]) {
      if (["python", "rust", "sql", "r", "axon"].includes(language)) {
        expect(implementation.status).toBe("implemented");
        expect(implementation.path).not.toBeNull();
        if (language === "sql")
          expect(implementation.path).toBe(
            `packages/sql/apar/rules/${card.id.slice("apar.".length)}.sql`,
          );
      } else {
        expect(implementation.status).toBe("not_implemented");
        expect(implementation.path).toBeNull();
      }
    }
    await page.goto(`/#rules/${card.id}`);
    const article = page.getByRole("article").filter({
      has: page.getByRole("heading", {
        level: 1,
        name: card.title,
        exact: true,
      }),
    });
    await expect(article.getByRole("heading", { level: 1 })).toHaveText(
      card.title,
    );
    await expect(
      article.locator(".badge").filter({ hasText: /^draft/ }),
    ).toBeVisible();
    await expect(article).toContainText("APAR modes are not G36 states");
    await expect(article).toContainText(
      "starts occupied and mode clocks concurrently",
    );
    await expect(article).toContainText(
      "Only exact 60-second links contribute duration",
    );
    await expect(article.getByRole("status")).toContainText("fault seconds");
    await expect(
      article.getByRole("heading", { name: "Try the rule", exact: true }),
    ).toHaveCount(1);
    await expect(
      article.getByRole("combobox", { name: "Example", exact: true }),
    ).toHaveCount(1);
    await expect(
      article.getByText("See this condition in the operating-state system", {
        exact: true,
      }),
    ).toHaveCount(0);
    const eligibility = article.getByRole("heading", {
      name: "Input eligibility",
      exact: true,
    });
    if (card.id === "apar.r02" || card.id === "apar.r18") {
      await expect(eligibility).toBeVisible();
      const section = eligibility.locator("..");
      await expect(section).toContainText(
        "False or unknown eligibility is unassessed",
      );
      await expect(section).toContainText(
        "valid role-local measurement banks and occupied/mode clocks continue",
      );
      await expect(section).not.toContainText("fan activation");
      await expect(section).not.toContainText("Commissioning test mode");
    } else {
      await expect(eligibility).toHaveCount(0);
    }
  }
  expect(workers.some((url) => url.includes("engine.worker"))).toBe(true);
  expect(errors).toEqual([]);
});

test("APAR availability filters retain definitions without inventing verification", async ({
  page,
  request,
}) => {
  const catalog: Catalog = await (await request.get("/rules.json")).json();
  const apar = catalog.rules.filter(
    (rule: { family: string }) => rule.family === "apar",
  );
  expect(apar).toHaveLength(28);
  for (const rule of apar) {
    const verified = Object.entries(rule.verification)
      .filter(([, cell]) => cell.status === "verified")
      .map(([language]) => language)
      .sort();
    expect([...rule.verifiedLanguages].sort()).toEqual(verified);
  }
  await page.goto("/#rules");
  await page.getByLabel("Family", { exact: true }).selectOption("apar");
  await page.getByLabel("Review status", { exact: true }).selectOption("draft");
  await expect(page.locator(".catalog-cards article")).toHaveCount(28);
  for (const language of ["python", "sql"]) {
    await page
      .getByLabel("Vector-verified language", { exact: true })
      .selectOption(language);
    await expect(page.locator(".catalog-cards article")).toHaveCount(
      apar.filter((rule) => rule.verification[language].status === "verified")
        .length,
    );
  }
  await page
    .getByLabel("Vector-verified language", { exact: true })
    .selectOption("");
  await expect(page.locator(".catalog-cards article")).toHaveCount(28);
});

for (const id of ["apar.r02", "apar.r18", "apar.r21"]) {
  test(`${id}: mobile finite bounds and logic remain accessible with keyboard navigation`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(`/#rules/${id}`);
    await page.addStyleTag({
      content: "body {font-family:Arial,sans-serif;font-size:18px}",
    });
    const bounds = page.getByRole("region", {
      name: "Parameter defaults and bounds",
      exact: true,
    });
    await bounds.scrollIntoViewIfNeeded();
    await expect(bounds).toHaveAttribute("tabindex", "0");
    await expect(bounds).toContainText("1.7976931348623157e+308");
    const boundsOverflow = await bounds.evaluate(
      (element) => element.scrollWidth > element.clientWidth,
    );
    await bounds.focus();
    await expect(bounds).toBeFocused();
    await page.keyboard.press("ArrowRight");
    if (boundsOverflow) {
      await expect
        .poll(() => bounds.evaluate((element) => element.scrollLeft))
        .toBeGreaterThan(0);
    } else {
      expect(await bounds.evaluate((element) => element.scrollLeft)).toBe(0);
      await expect(bounds).toBeFocused();
    }
    const logic = page.getByRole("region", {
      name: "Rule expression diagram viewer",
      exact: true,
    });
    await logic.scrollIntoViewIfNeeded();
    expect(
      await logic.evaluate(
        (element) => element.scrollWidth > element.clientWidth,
      ),
    ).toBe(true);
    await logic.focus();
    await expect(logic).toBeFocused();
    await page.keyboard.press("ArrowRight");
    await expect
      .poll(() => logic.evaluate((element) => element.scrollLeft))
      .toBeGreaterThan(0);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    const audit = await new AxeBuilder({ page }).analyze();
    expect(audit.violations).toEqual([]);
  });
}
