import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync, readdirSync } from "node:fs";

const lessons = readdirSync("src/data/lessons").map((file) =>
  JSON.parse(readFileSync(`src/data/lessons/${file}`, "utf8")),
);

for (const lesson of lessons.filter((item) => item.status !== "pre-native")) {
  test(`${lesson.id}: deep link, original reasoning and actual native demo`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const demoSection = lesson.sections.find(
      (section: { demo?: unknown }) => section.demo,
    );
    const card = JSON.parse(
      readFileSync(
        `src/data/generated/rule-${demoSection.demo.ruleId}.json`,
        "utf8",
      ),
    );
    const expected = card.vectors.find(
      (vector: { case: { id: string } }) =>
        vector.case.id === card.workedExample,
    ).expected.summary;
    await page.goto(`/#learn/${lesson.id}/${demoSection.id}`);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      lesson.title,
    );
    await expect(
      page.getByRole("complementary", { name: "Worked reasoning" }),
    ).toBeAttached();
    // Lesson text alone must not start a worker or load a large rule payload.
    expect(
      await page.evaluate(
        () =>
          performance
            .getEntriesByType("resource")
            .filter((item) => /rule-(?:g36|oba)|engine\.worker/.test(item.name))
            .length,
      ),
    ).toBe(0);
    await page.getByRole("button", { name: "Open live example" }).click();
    const status = page.locator(".lesson-demo [role=status]");
    await expect(status).toContainText(
      `${expected.status} · ${expected.faultSeconds} fault seconds`,
    );
    await expect(
      page.getByRole("combobox", { name: "Example", exact: true }),
    ).toHaveValue(card.workedExample);
    await expect(page.locator("[role=alert]")).toHaveCount(0);
    const results = await new AxeBuilder({ page }).analyze();
    expect(
      results.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact ?? ""),
      ),
    ).toEqual([]);
    expect(errors).toEqual([]);
  });
}

test("state map preserves every card membership and distinguishes state-free checks", async ({
  page,
}) => {
  await page.goto("/#learn/g36-system/g36-system-map");
  const states = page.locator(".state-map > li");
  await expect(states).toHaveCount(5);
  for (const [index, count] of [8, 9, 9, 8, 4].entries()) {
    await expect(states.nth(index).getByRole("link")).toHaveCount(count);
    await expect(
      states.nth(index).getByRole("link", { name: /FC01 / }),
    ).toBeVisible();
    await expect(
      states.nth(index).getByRole("link", { name: /FC04 / }),
    ).toBeVisible();
  }
  await expect(page.locator(".operating-states")).toContainText(
    "FC01–FC03 do not require a state input",
  );
  await expect(states.nth(1).getByRole("link", { name: /FC13 / })).toHaveCount(
    0,
  );
  await states.nth(1).getByRole("link", { name: /FC08 / }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Supply and mixed-air temperatures disagree in free cooling",
  );
  await page
    .getByText("See this condition in the operating-state system", {
      exact: true,
    })
    .click();
  await expect(page.locator(".state-map a[aria-current=page]")).toHaveCount(1);
});

test("learning index and section navigation work on mobile in both themes", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const theme of ["light", "dark"]) {
    await page.goto("/#learn");
    await page
      .getByRole("combobox", { name: "Theme", exact: true })
      .selectOption(theme);
    await expect(page.locator(".lesson-list > li")).toHaveCount(lessons.length);
    await page
      .getByRole("link", {
        name: "Sensor error and tolerance terms",
        exact: true,
      })
      .click();
    await page
      .getByRole("navigation", { name: "Lesson sections" })
      .getByRole("link")
      .last()
      .click();
    await expect(page).toHaveURL(/#learn\/sensor-error\/sensor-error-path$/);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.getByRole("button", { name: "Open live example" }).focus();
    await page.keyboard.press("Enter");
    await expect(page.locator(".lesson-demo [role=status]")).toContainText(
      "fault seconds",
    );
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  }
  await page.goto("/#learn/no-such-lesson");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Lesson not found",
  );
});
