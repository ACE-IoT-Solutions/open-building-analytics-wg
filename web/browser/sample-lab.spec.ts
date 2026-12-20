import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
import { sampleStories } from "../src/lib/samples/catalog";

test("ten sample stories render actual worker flags matching their independent vectors", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const capture = window as unknown as { sampleReplies: unknown[] };
    capture.sampleReplies = [];
    const Original = window.Worker;
    window.Worker = class extends Original {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        this.addEventListener("message", (event) => {
          if (event.data?.result?.summary)
            capture.sampleReplies.push(event.data.result);
        });
      }
    };
  });
  for (const story of sampleStories) {
    await page.goto(`/#samples/${story.id}`);
    await expect(page.locator(".sample-verdict")).toBeVisible();
    const actual = await page.evaluate(() => {
      const result = (
        window as unknown as {
          sampleReplies: {
            raw: Int8Array;
            confirmed: Int8Array;
            summary: Record<string, unknown>;
          }[];
        }
      ).sampleReplies.at(-1)!;
      return {
        upper: Array.from(result.raw),
        lower: Array.from(result.confirmed),
        totals: result.summary,
      };
    });
    const rule = JSON.parse(
      readFileSync(
        new URL(
          `../src/data/generated/rule-${story.ruleId}.json`,
          import.meta.url,
        ),
        "utf8",
      ),
    );
    const vector = rule.vectors.find(
      (item: { case: { id: string } }) => item.case.id === story.caseId,
    );
    const expectedFlags = (values: (boolean | null)[]) =>
      values.map((value) => (value === null ? -1 : Number(value)));
    expect(actual.upper, story.id).toEqual(expectedFlags(vector.expected.raw));
    expect(actual.lower, story.id).toEqual(
      expectedFlags(vector.expected.confirmed),
    );
    for (const [key, value] of Object.entries(vector.expected.summary))
      expect(actual.totals[key], story.id).toEqual(value);
    await expect(page.locator(".sample-picker a")).toHaveCount(10);
    expect(await page.locator('svg [d*="NaN"]').count()).toBe(0);
    for (const name of ["input.csv", "expected.json"]) {
      expect(
        (
          await page.request.get(
            `/vectors/${story.ruleId}/${story.caseId}/${name}`,
          )
        ).status(),
      ).toBe(200);
    }
  }
});

test("theme follows system changes, persists explicit choices and keeps keyboard inspection", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto("/#samples/pressure-persistence");
  await expect(page.locator(".sample-verdict")).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("data-ace-theme", "light");
  await page.emulateMedia({ colorScheme: "dark" });
  await expect(page.locator("html")).toHaveAttribute("data-ace-theme", "dark");
  await page.getByLabel("Theme", { exact: true }).selectOption("light");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-ace-theme", "light");
  await expect(page.locator(".sample-verdict")).toBeVisible();
  await page.getByLabel("Units", { exact: true }).selectOption("Imperial");
  await expect(page.locator(".sample-inspector")).toContainText("in. w.g.");
  await page.locator("#lab-sample").focus();
  await page.keyboard.press("Home");
  await expect(page.locator("#lab-sample")).toHaveValue("0");
  await page.keyboard.press("ArrowRight");
  await expect(page.locator("#lab-sample")).toHaveValue("1");
  await page.setViewportSize({ width: 390, height: 844 });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  const chart = page.locator(".trace-scroll");
  expect(
    await chart.evaluate(
      (element) => element.scrollWidth <= element.clientWidth + 1,
    ),
  ).toBe(true);
});

test("unavailable storage still permits theme selection and local evaluation", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "light" });
  await page.addInitScript(() =>
    Object.defineProperty(window, "localStorage", {
      configurable: true,
      get() {
        throw new Error("Preference storage unavailable");
      },
    }),
  );
  await page.goto("/#samples/fan-off");
  await expect(page.locator(".sample-verdict")).toContainText("Not applicable");
  await page.getByLabel("Theme", { exact: true }).selectOption("dark");
  await expect(page.locator("html")).toHaveAttribute("data-ace-theme", "dark");
});

for (const theme of ["light", "dark"] as const) {
  test(`pilot accessibility in ${theme} theme on desktop and mobile`, async ({
    page,
  }) => {
    await page.goto("/#samples/missing-temperature");
    await expect(page.locator(".sample-verdict")).toBeVisible();
    await page.getByLabel("Theme", { exact: true }).selectOption(theme);
    await expect(page.locator("html")).toHaveAttribute("data-ace-theme", theme);
    await expect(page.locator("#lab-sample")).toHaveValue("1");
    await expect(page.locator(".sample-inspector")).toContainText("Missing");
    for (const width of [1440, 390]) {
      await page.setViewportSize({ width, height: 1000 });
      const results = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      expect(
        results.violations.map((v) => ({
          id: v.id,
          nodes: v.nodes.map((n) => n.target),
        })),
      ).toEqual([]);
    }
  });
}
