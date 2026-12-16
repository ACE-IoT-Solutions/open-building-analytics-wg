import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
for (const channel of [
  "pressure",
  "temperature",
  "delta",
  "pressureReset",
  "temperatureReset",
]) {
  for (const theme of ["dark", "light"]) {
    for (const width of [1440, 390]) {
      test(`${channel} ${theme} ${width}: readable declared bindings`, async ({
        page,
      }, info) => {
        await page.setViewportSize({ width, height: 1000 });
        const requests: string[] = [];
        page.on("request", (request) => requests.push(request.url()));
        await page.goto(
          `/tests/fixtures/hot-water-schematic.html?rule=${channel}&theme=${theme}`,
        );
        const viewer = page.getByRole("region", {
          name: "Hot-water diagram viewer",
        });
        await expect(viewer).toBeVisible();
        await expect(viewer.locator("[data-point-role]")).toHaveCount(
          channel === "pressure" ? 8 : 7,
        );
        await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        const buttons = page.locator("button[data-role]");
        await expect(buttons).toHaveCount(channel === "pressure" ? 8 : 7);
        await expect(
          buttons.filter({ hasText: "(when supplied)" }),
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
          await button.press("Space");
          await expect(button).toHaveAttribute("aria-pressed", "false");
          await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        }

        const geometry = await page.evaluate(() => {
          const svg = document.querySelector(
            ".water-scroll svg",
          ) as SVGSVGElement;
          const box = svg.viewBox.baseVal;
          const clipped = [...svg.querySelectorAll("text")]
            .filter((text) => {
              const b = text.getBBox();
              // getBBox is local to the translated point group; compare all
              // corners in root viewBox coordinates, including nested transforms.
              const transform = svg
                .getScreenCTM()!
                .inverse()
                .multiply(text.getScreenCTM()!);
              const corners = [
                [b.x, b.y],
                [b.x + b.width, b.y],
                [b.x, b.y + b.height],
                [b.x + b.width, b.y + b.height],
              ].map(([x, y]) => new DOMPoint(x, y).matrixTransform(transform));
              return corners.some(
                (p) =>
                  p.x < box.x ||
                  p.y < box.y ||
                  p.x > box.x + box.width ||
                  p.y > box.y + box.height,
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
              !url.startsWith("http://127.0.0.1:4361/"),
          ),
        ).toEqual([]);
        await page.screenshot({
          path: info.outputPath("hot-water.png"),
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
