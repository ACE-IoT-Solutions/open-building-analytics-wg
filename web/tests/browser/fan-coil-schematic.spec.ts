import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
for (const channel of ["fc01", "fc02", "fc03", "fc04", "fc05"]) {
  for (const theme of ["dark", "light"]) {
    for (const width of [1440, 390]) {
      test(`${channel} ${theme} ${width}: readable declared bindings`, async ({
        page,
      }, info) => {
        await page.setViewportSize({ width, height: 1000 });
        const requests: string[] = [];
        page.on("request", (request) => requests.push(request.url()));
        await page.goto(
          `/tests/fixtures/fan-coil-schematic.html?rule=${channel}&theme=${theme}`,
        );
        const viewer = page.getByRole("region", {
          name: "Fan-coil diagram viewer",
        });
        await expect(viewer).toBeVisible();
        await expect(viewer.locator("[data-point-role]")).toHaveCount(
          channel === "fc01" ? 5 : 7,
        );
        await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        const buttons = page.locator("button[data-role]");
        await expect(buttons).toHaveCount(channel === "fc01" ? 5 : 7);
        await expect(
          buttons.filter({ hasText: "(when installed)" }),
        ).toHaveCount(2);
        for (const button of await buttons.all()) {
          const role = (await button.getAttribute("data-role"))!;
          await button.focus();
          await page.keyboard.press("Enter");
          await expect(button).toHaveAttribute("aria-pressed", "true");
          await expect(viewer.locator(".point-highlighted")).toHaveCount(1);
          await expect(
            viewer.locator(`[data-point-role="${role}"]`),
          ).toHaveClass(/point-highlighted/);
        }
        const last = buttons.last();
        await last.press("Space");
        await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        const geometry = await page.evaluate(() => {
          const svg = document.querySelector(
            ".fcu-scroll svg",
          ) as SVGSVGElement;
          const box = svg.viewBox.baseVal;
          const clipped = [...svg.querySelectorAll("text")]
            .filter((text) => {
              const b = text.getBBox();
              return (
                b.x < box.x ||
                b.y < box.y ||
                b.x + b.width > box.width ||
                b.y + b.height > box.height
              );
            })
            .map((text) => text.textContent);
          return {
            clipped,
            pageOverflow: document.documentElement.scrollWidth > innerWidth,
          };
        });
        expect(geometry.clipped).toEqual([]);
        expect(geometry.pageOverflow).toBe(false);
        if (width === 390) {
          await viewer.focus();
          await page.keyboard.press("ArrowRight");
          await expect
            .poll(() => viewer.evaluate((el) => el.scrollLeft))
            .toBeGreaterThan(0);
        }
        const audit = await new AxeBuilder({ page }).analyze();
        expect(
          audit.violations.filter((v) =>
            ["serious", "critical"].includes(v.impact || ""),
          ),
        ).toEqual([]);
        expect(
          requests.filter(
            (url) =>
              url.includes(".wasm") ||
              !url.startsWith("http://127.0.0.1:4360/"),
          ),
        ).toEqual([]);
        await page.screenshot({
          path: info.outputPath("fan-coil.png"),
          fullPage: true,
        });
        await info.attach("geometry", {
          body: JSON.stringify(geometry),
          contentType: "application/json",
        });
      });
    }
  }
}
