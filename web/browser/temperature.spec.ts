import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const id of ["g36.mzvav.fc02", "g36.mzvav.fc03"]) {
  test(`${id}: adjusted-bound math and mixing-point context`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`/#rules/${id}`);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    const math = page.locator(".katex-mathml annotation").first();
    await expect(math).toContainText(id.endsWith("02") ? "\\min" : "\\max");
    await expect(page.locator(".katex-error")).toHaveCount(0);
    const diagram = page.getByRole("img", {
      name: "Air handler signal locations",
    });
    for (const role of [
      "mixed_air_temperature",
      "return_air_temperature",
      "outdoor_air_temperature_reference",
    ]) {
      await expect(diagram.locator(`#point-${role} circle`)).toHaveCount(1);
      await expect(diagram.locator(`#point-${role} text`)).toBeVisible();
    }
    await expect(diagram.locator("#ahu-description")).toContainText("mixing");
    const symbol = page.getByRole("row").filter({
      has: page.getByRole("cell", {
        name: "Independent trailing mixed-air mean",
        exact: true,
      }),
    });
    await symbol.hover();
    await expect(diagram.locator("#point-mixed_air_temperature")).toHaveClass(
      /point-highlighted/,
    );
    const logic = page.getByRole("img", { name: /Rule expression graph/ });
    await expect(
      logic
        .locator("text")
        .filter({ hasText: id.endsWith("02") ? /^min$/ : /^max$/ }),
    ).toHaveCount(1);
    await expect(page.getByRole("alert")).toHaveCount(0);
    const violations = (
      await new AxeBuilder({ page }).analyze()
    ).violations.filter((item) =>
      ["serious", "critical"].includes(item.impact || ""),
    );
    expect(violations).toEqual([]);
    expect(errors).toEqual([]);
  });

  test(`${id}: processed reference means differ from current observations`, async ({
    page,
  }) => {
    await page.goto(`/#rules/${id}`);
    await expect(page.getByRole("status")).toContainText("60 fault seconds");
    await page
      .getByRole("combobox", { name: "Example", exact: true })
      .selectOption("reference-means-vs-current");
    await expect(page.getByRole("status")).toContainText("120 fault seconds");
    const table = page.getByRole("table", {
      name: "Actual inputs and processed operands at the selected sample",
    });
    const current = id.endsWith("02") ? "10 °C" : "30 °C";
    for (const [index, role, diagnostic] of [
      [1, "return_air_temperature", "averagedReturnAirTemperature"],
      [3, "outdoor_air_temperature_reference", "averagedOutdoorAirTemperature"],
    ] as const) {
      await page.getByLabel("Inspect sample").fill(String(index));
      await expect(
        table.locator(`[data-input-role="${role}"]`).getByRole("cell").nth(1),
      ).toHaveText(current);
      const processed = table.locator(`[data-diagnostic="${diagnostic}"]`);
      await expect(processed).toHaveAttribute("data-operand-role", role);
      await expect(processed.getByRole("cell").nth(1)).toHaveText("20");
      await expect(
        table.locator('[data-diagnostic="averagedMixedAirTemperature"]'),
      ).toHaveAttribute("data-operand-role", "mixed_air_temperature");
    }
    // All three windows are independent; none requires an AHU-state input.
    await expect(
      table.locator('[data-input-role="operating_state"]'),
    ).toHaveCount(0);
    for (const name of [
      "mixedAirSmoothingSeconds",
      "returnAirSmoothingSeconds",
      "outdoorAirSmoothingSeconds",
    ])
      await expect(page.locator(`#${name}`)).toBeVisible();
  });
}

for (const id of ["g36.mzvav.fc02", "g36.mzvav.fc03"]) {
  test(`${id}: mobile diagram preserves readable labels and native keyboard scrolling`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(`/#rules/${id}`);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    // Exercise a wider fallback font: Linux source-path text previously exceeded 390px.
    await page.addStyleTag({
      content: "body { font-family: Arial, sans-serif; font-size: 18px; }",
    });
    const viewer = page.getByRole("region", {
      name: "Air handler diagram viewer",
      exact: true,
    });
    const geometry = await viewer.evaluate((element) => {
      const svg = element.querySelector("svg")!;
      const label = svg.querySelector("#point-mixed_air_temperature text")!;
      return {
        viewer: element.clientWidth,
        content: element.scrollWidth,
        svg: svg.getBoundingClientRect().width,
        labelPixels:
          (Number.parseFloat(getComputedStyle(label).fontSize) *
            svg.getBoundingClientRect().width) /
          860,
        page: document.documentElement.scrollWidth,
        viewport: innerWidth,
      };
    });
    expect(geometry.svg).toBeGreaterThanOrEqual(860);
    expect(geometry.labelPixels).toBeGreaterThanOrEqual(12);
    expect(geometry.content).toBeGreaterThan(geometry.viewer);
    const overflowText = await page.evaluate(() => {
      const walker = document.createTreeWalker(
        document.body,
        NodeFilter.SHOW_TEXT,
      );
      const offenders: { text: string; right: number }[] = [];
      while (walker.nextNode()) {
        const node = walker.currentNode;
        const range = document.createRange();
        range.selectNodeContents(node);
        const right = range.getBoundingClientRect().right;
        if (right <= innerWidth) continue;
        let clipped = false;
        for (
          let parent = node.parentElement;
          parent;
          parent = parent.parentElement
        )
          if (
            ["auto", "scroll", "hidden"].includes(
              getComputedStyle(parent).overflowX,
            )
          ) {
            clipped = true;
            break;
          }
        if (!clipped)
          offenders.push({
            text: node.textContent?.slice(0, 300) || "",
            right,
          });
      }
      return offenders;
    });
    expect(geometry.page, JSON.stringify(overflowText)).toBeLessThanOrEqual(
      geometry.viewport,
    );
    // Reach the labeled region through actual tab navigation, then let the browser scroll it.
    for (
      let index = 0;
      index < 30 &&
      !(await viewer.evaluate((element) => element === document.activeElement));
      index++
    )
      await page.keyboard.press("Tab");
    await expect(viewer).toBeFocused();
    await page.keyboard.press("ArrowRight");
    await expect
      .poll(() => viewer.evaluate((element) => element.scrollLeft))
      .toBeGreaterThan(0);
    await expect(page.locator("#ahu-scroll-instructions")).toContainText(
      "left/right arrow keys",
    );
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
    await page
      .locator("summary")
      .filter({ hasText: "Worked-example derivation and notes" })
      .click();
    await expect(
      page
        .getByRole("region", { name: "Rule note table", exact: true })
        .first(),
    ).toBeVisible();
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
  });
}
