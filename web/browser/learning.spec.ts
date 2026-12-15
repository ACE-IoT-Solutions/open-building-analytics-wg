import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync, readdirSync } from "node:fs";
import { vpaccExpected } from "./vpacc-native-fixtures";

const lessons = readdirSync("src/data/lessons").map((file) =>
  JSON.parse(readFileSync(`src/data/lessons/${file}`, "utf8")),
);

for (const lesson of lessons.filter((item) => item.status !== "pre-native")) {
  test(`${lesson.id}: deep link, original reasoning and actual native demo`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    if (lesson.status === "native-completed-window") {
      expect(lesson.id).toBe("aircx-completed-windows");
      expect(lesson.nativeRules).toHaveLength(17);
      const reasoning = lesson.sections.find(
        (section: { workedExample?: unknown }) => section.workedExample,
      );
      expect(reasoning).toBeDefined();
      await page.goto(`./#learn/${lesson.id}/${reasoning.id}`);
      await expect(page.getByRole("heading", { level: 1 })).toHaveText(
        lesson.title,
      );
      await expect(
        page.getByRole("complementary", { name: "Worked reasoning" }),
      ).toBeVisible();
      const examples = page.getByRole("complementary", {
        name: "Native completed-window examples",
      });
      await expect(examples).toBeVisible();
      await expect(examples.getByRole("link")).toHaveCount(17);
      await expect(
        page.getByRole("button", { name: "Open live example" }),
      ).toHaveCount(0);
      for (const id of lesson.nativeRules) {
        await expect(
          examples.getByRole("link", { name: id, exact: true }),
        ).toHaveAttribute("href", `#rules/${id}`);
      }
      await examples
        .getByRole("link", { name: lesson.nativeRules[0], exact: true })
        .click();
      await page
        .getByRole("button", { name: "Evaluate native C6", exact: true })
        .click();
      const output = page.getByRole("region", {
        name: "Actual native completed-window result",
        exact: true,
      });
      await expect(output).toBeVisible();
      await expect(output).toContainText(lesson.nativeRules[0]);
      await expect(output).not.toContainText("fault seconds");
      const results = await new AxeBuilder({ page }).analyze();
      expect(
        results.violations.filter((item) =>
          ["serious", "critical"].includes(item.impact ?? ""),
        ),
      ).toEqual([]);
      expect(errors).toEqual([]);
      return;
    }
    if (lesson.status === "native-commissioned-batch") {
      expect(lesson.id).toBe("cusum");
      expect(lesson.nativeRules).toEqual([
        "vpacc.airflow",
        "vpacc.zone-temperature",
        "vpacc.reheat-differential",
      ]);
      const reasoning = lesson.sections.find(
        (section: { workedExample?: unknown }) => section.workedExample,
      );
      expect(reasoning).toBeDefined();
      const lessonUrl = `./#learn/${lesson.id}/${reasoning.id}`;
      await page.goto(lessonUrl);
      await expect(page).toHaveURL(
        new RegExp(`#learn/${lesson.id}/${reasoning.id}$`),
      );
      await expect(page.getByRole("heading", { level: 1 })).toHaveText(
        lesson.title,
      );
      const explanation = page.getByRole("complementary", {
        name: "Worked reasoning",
      });
      await expect(explanation).toBeVisible();
      for (const text of [
        reasoning.workedExample.prompt,
        ...reasoning.workedExample.reasoning,
        reasoning.workedExample.answer,
      ])
        await expect(explanation).toContainText(text);
      const examples = page.getByRole("complementary", {
        name: "Native commissioned VPACC batches",
      });
      await expect(examples.getByRole("link")).toHaveCount(3);
      await expect(
        page.getByRole("button", { name: "Open live example" }),
      ).toHaveCount(0);
      expect(page.workers()).toHaveLength(0);
      for (const id of lesson.nativeRules)
        await expect(examples.locator(`a[href="#rules/${id}"]`)).toContainText(
          id,
        );
      for (const id of lesson.nativeRules) {
        await page.goto(lessonUrl);
        await examples.locator(`a[href="#rules/${id}"]`).click();
        const workspace = page.getByRole("region", {
          name: "Native commissioned VPACC workspace",
          exact: true,
        });
        await expect(workspace).toBeVisible();
        const load = workspace.getByRole("button", {
          name: "Load hand preset and evaluate natively",
          exact: true,
        });
        await expect(load).toBeEnabled();
        await load.click();
        await expect(
          page.getByRole("region", {
            name: "Native signed VPACC observation view",
            exact: true,
          }),
        ).toHaveAttribute("data-view-index", "0");
        const card = JSON.parse(
          readFileSync(`src/data/generated/rule-${id}.json`, "utf8"),
        );
        const vector = card.vectors.find(
          (item: { case: { id: string } }) =>
            item.case.id === card.workedExample,
        );
        const rich = vpaccExpected.find(
          (item) =>
            item.identity ===
            `original73/${id.slice("vpacc.".length)}/${card.workedExample}`,
        );
        expect(rich).toBeDefined();
        const pending = page.waitForEvent("download");
        await workspace
          .getByRole("button", {
            name: "Download full rich native VPACC JSON",
            exact: true,
          })
          .click();
        const actual = JSON.parse(
          readFileSync((await (await pending).path())!, "utf8"),
        );
        expect(Object.keys(actual).sort()).toEqual([
          "confirmed",
          "diagnostics",
          "policyId",
          "raw",
          "summary",
        ]);
        expect(actual).toEqual(rich.expected);
        expect(actual.raw).toEqual(vector.expected.raw);
        expect(actual.confirmed).toEqual(vector.expected.confirmed);
        expect(actual.summary).toEqual(vector.expected.summary);
        expect(actual.diagnostics.upperCusum).toEqual(
          vector.expected.diagnostics.upperCusum,
        );
        expect(actual.diagnostics.lowerCusum).toEqual(
          vector.expected.diagnostics.lowerCusum,
        );
        const results = await new AxeBuilder({ page }).analyze();
        expect(
          results.violations.filter((item) =>
            ["serious", "critical"].includes(item.impact ?? ""),
          ),
        ).toEqual([]);
      }
      expect(errors).toEqual([]);
      return;
    }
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
    await page.goto(`./#learn/${lesson.id}/${demoSection.id}`);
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
  await page.goto("./#learn/g36-system/g36-system-map");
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
    await page.goto("./#learn");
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
  await page.goto("./#learn/no-such-lesson");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Lesson not found",
  );
});
