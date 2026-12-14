import { test, expect } from "@playwright/test";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";

const directory = resolve("../rules/apar");
const cards = readdirSync(directory)
  .sort()
  .map((name) =>
    JSON.parse(readFileSync(resolve(directory, name, "card.yaml"), "utf8")),
  );

test("all 28 APAR definitions remain draft metadata without live execution", async ({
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
    for (const implementation of Object.values(card.implementations) as {
      status: string;
      path: string | null;
    }[]) {
      expect(implementation.status).toBe("not_implemented");
      expect(implementation.path).toBeNull();
    }
    await page.goto(`/#rules/${card.id}`);
    const article = page.locator("article");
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
      "Sampling must form exact 60-second links",
    );
    await expect(article).toContainText(
      "Interactive evaluation awaits a native Rust implementation",
    );
    await expect(
      article.getByRole("heading", { name: "Try the rule", exact: true }),
    ).toHaveCount(0);
    await expect(article.getByRole("slider")).toHaveCount(0);
    await expect(article.getByLabel("Example", { exact: true })).toHaveCount(0);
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
  expect(workers).toEqual([]);
  expect(errors).toEqual([]);
});
