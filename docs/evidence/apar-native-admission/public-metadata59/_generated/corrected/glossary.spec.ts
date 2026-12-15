import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
import type { GlossaryEntry } from "../src/data/glossary";
const glossary: GlossaryEntry[] = JSON.parse(
  readFileSync("src/data/glossary.generated.json", "utf8"),
).entries;

test("first-use links preserve lesson text and keyboard-navigate to exact authority", async ({
  page,
}) => {
  const requested: string[] = [];
  page.on("request", (request) => requested.push(request.url()));
  await page.goto("/open-building-analytics-wg/#learn/time");
  const lesson = JSON.parse(readFileSync("src/data/lessons/time.json", "utf8"));
  expect(await page.locator(".lesson-section > p").allTextContents()).toEqual(
    lesson.sections.flatMap((section: { body: string[] }) => section.body),
  );
  const links = page.locator('.lesson-section a[href^="#glossary/"]');
  const hrefs = await links.evaluateAll((nodes) =>
    nodes.map((node) => node.getAttribute("href")),
  );
  expect(new Set(hrefs).size).toBe(hrefs.length);
  const link = page.locator('a[href="#glossary/confirmation"]').first();
  await link.focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#glossary\/confirmation$/);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "confirmation",
  );
  await expect(page.locator("main")).toContainText(
    glossary.find((entry) => entry.id === "confirmation")!.definition,
  );
  await expect(
    page.getByRole("link", { name: "Read the authoritative Vocabulary table" }),
  ).toHaveAttribute(
    "href",
    /\/blob\/[a-f0-9]{40}\/spec\/README.md#vocabulary$/,
  );
  expect(requested.some((url) => /quiz-bank|quiz-questions/.test(url))).toBe(
    false,
  );
  const audit = await new AxeBuilder({ page }).analyze();
  expect(
    audit.violations.filter((item) =>
      ["serious", "critical"].includes(item.impact ?? ""),
    ),
  ).toEqual([]);
});

test("all authoritative terms remain readable on mobile and unknown links are explicit", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const theme of ["light", "dark"]) {
    await page.goto("/open-building-analytics-wg/#glossary");
    await page
      .getByRole("combobox", { name: "Theme", exact: true })
      .selectOption(theme);
    await expect(
      page
        .getByRole("navigation", { name: "Glossary terms" })
        .getByRole("link"),
    ).toHaveCount(glossary.length);
    await page
      .getByRole("navigation", { name: "Glossary terms" })
      .getByRole("link", { name: "coverage", exact: true })
      .click();
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      "coverage",
    );
    await page.getByText("Vocabulary source identity", { exact: true }).click();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  }
  await page.goto("/open-building-analytics-wg/#glossary/not-a-term");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Glossary term not found",
  );
});
