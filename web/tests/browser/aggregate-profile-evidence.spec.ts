import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
for (const mode of ["actual", "mechanics", "missing", "failing"]) {
  for (const theme of ["dark", "light"]) {
    for (const width of [1440, 390]) {
      test(`${mode} ${theme} ${width}: separate aggregate evidence`, async ({
        page,
      }, info) => {
        await page.setViewportSize({ width, height: 1000 });
        const requests: string[] = [];
        page.on("request", (r) => requests.push(r.url()));
        await page.goto(
          `/tests/fixtures/aggregate-profile-evidence.html?mode=${mode}&theme=${theme}`,
        );
        const section = page.getByRole("region", {
          name: "OA aggregate profile evidence",
          exact: true,
        });
        await expect(
          section.getByRole("heading", {
            name: "OA aggregate profile — Level 1",
          }),
        ).toBeVisible();
        await expect(section.locator("[data-profile-language]")).toHaveCount(6);
        if (mode === "mechanics") {
          await expect(
            section.locator("[data-profile-language=python]"),
          ).toContainText("verified");
          await expect(
            section.locator("[data-profile-language=python]"),
          ).toContainText("101 / 101");
          await expect(
            section.locator("[data-profile-language=r]"),
          ).toContainText("not implemented");
        } else if (mode === "missing") {
          await expect(section).toContainText(
            "Current aggregate profile evidence is unavailable",
          );
          await expect(section).not.toContainText("verified");
        } else if (mode === "failing") {
          await expect(
            section.locator("[data-profile-language=rust]"),
          ).toContainText("failing");
        } else {
          const globalRow = page
            .locator("table tbody tr")
            .filter({ has: page.locator('a[href="#rules/openfdd.oa-1"]') });
          await expect(globalRow).not.toContainText("verified");
          await expect(globalRow).toContainText("not implemented");
        }
        const viewer = section.getByRole("region", {
          name: "OA aggregate profile — Level 1",
          exact: true,
        });
        if (width === 390) {
          await viewer.focus();
          await page.keyboard.press("ArrowRight");
          await expect
            .poll(() => viewer.evaluate((el) => el.scrollLeft))
            .toBeGreaterThan(0);
        }
        expect(
          await page.evaluate(
            () => document.documentElement.scrollWidth > innerWidth,
          ),
        ).toBe(false);
        expect(
          await section.locator("dd code").evaluateAll((nodes) =>
            nodes.every((node) => {
              const range = document.createRange();
              range.selectNodeContents(node);
              const bounds = node.closest("section")!.getBoundingClientRect();
              return Array.from(range.getClientRects()).every(
                (rect) =>
                  rect.left >= bounds.left && rect.right <= bounds.right,
              );
            }),
          ),
        ).toBe(true);
        const audit = await new AxeBuilder({ page })
          .include('[aria-label="OA aggregate profile evidence"]')
          .analyze();
        expect(
          audit.violations.filter((v) =>
            ["serious", "critical"].includes(v.impact || ""),
          ),
        ).toEqual([]);
        expect(
          requests.filter(
            (url) =>
              url.includes(".wasm") ||
              !url.startsWith(new URL(page.url()).origin + "/"),
          ),
        ).toEqual([]);
        await viewer.evaluate((el) => (el.scrollLeft = 0));
        await section.screenshot({
          path: info.outputPath("aggregate-evidence.png"),
        });
      });
    }
  }
}

for (const mode of ["actual", "missing"]) {
  for (const theme of ["dark", "light"]) {
    for (const width of [1440, 390]) {
      test(`utility ${mode} ${theme} ${width}: named SQL aggregate evidence`, async ({
        page,
      }, info) => {
        await page.setViewportSize({ width, height: 1000 });
        const requests: string[] = [];
        page.on("request", (request) => requests.push(request.url()));
        await page.goto(
          `/tests/fixtures/aggregate-profile-evidence.html?mode=${mode}&theme=${theme}`,
        );
        const section = page.getByRole("region", {
          name: "Utility SI aggregate profile evidence",
          exact: true,
        });
        await expect(
          section.getByRole("heading", {
            name: "Utility SI aggregate profile — Level 1",
          }),
        ).toBeVisible();
        await expect(section).toContainText("not measured fault time");
        if (mode === "actual") {
          await expect(section.getByRole("table")).toHaveCount(2);
          const sqlRows = section.locator("tbody tr").filter({
            has: page.getByRole("rowheader", { name: "sql", exact: true }),
          });
          await expect(sqlRows).toHaveCount(2);
          for (const row of await sqlRows.all()) {
            await expect(row).toContainText("verified");
            await expect(row).toContainText("7 / 7");
          }
          for (const rule of [
            "openfdd.util-interval",
            "openfdd.util-monthly",
          ]) {
            const global = page.locator("table tbody tr").filter({
              has: page.locator(`a[href="#rules/${rule}"]`),
            });
            await expect(global).not.toContainText("verified");
            await expect(global).toContainText("not implemented");
          }
          const report = await page.request.get(
            "/conformance/profile-results/utility-si-sql.json",
          );
          expect(report.ok()).toBe(true);
          expect((await report.json()).results).toHaveLength(14);
          if (width === 390) {
            const viewer = section.getByRole("region", {
              name: "openfdd.util-interval",
              exact: true,
            });
            await viewer.focus();
            await page.keyboard.press("ArrowRight");
            await expect
              .poll(() => viewer.evaluate((el) => el.scrollLeft))
              .toBeGreaterThan(0);
          }
        } else {
          await expect(section).toContainText(
            "Current utility aggregate profile evidence is unavailable",
          );
          await expect(section.getByRole("table")).toHaveCount(0);
          await expect(section).not.toContainText("verified");
        }
        expect(
          await page.evaluate(
            () => document.documentElement.scrollWidth > innerWidth,
          ),
        ).toBe(false);
        const audit = await new AxeBuilder({ page })
          .include('[aria-label="Utility SI aggregate profile evidence"]')
          .analyze();
        expect(
          audit.violations.filter((v) =>
            ["serious", "critical"].includes(v.impact || ""),
          ),
        ).toEqual([]);
        expect(
          requests.filter(
            (url) =>
              url.includes(".wasm") ||
              !url.startsWith(new URL(page.url()).origin + "/"),
          ),
        ).toEqual([]);
        await section.screenshot({
          path: info.outputPath("utility-evidence.png"),
        });
      });
    }
  }
}
