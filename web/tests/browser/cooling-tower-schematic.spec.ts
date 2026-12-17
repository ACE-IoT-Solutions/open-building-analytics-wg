/** Source-intake context only: no canonical card, SDK, sample trace or WASM claim. */
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
const intake = JSON.parse(
  readFileSync(
    new URL(
      "../../../docs/evidence/cw3-measurement-context-20261217/bindings.json",
      import.meta.url,
    ),
    "utf8",
  ),
) as {
  bindings: {
    name: string;
    sourceRole: string;
    sourceUnit: string;
    siPreviewUnit: string;
  }[];
};
for (const rule of ["CW-APR-1", "CW-FAN-1", "CW-OPT-1"])
  for (const units of ["source", "si-preview"])
    for (const theme of ["dark", "light"])
      for (const width of [1440, 390]) {
        test(`${rule} ${units} ${theme} ${width}: separate weather and proof bindings`, async ({
          page,
        }, info) => {
          await page.setViewportSize({ width, height: 1000 });
          const requests: string[] = [],
            workers: string[] = [],
            errors: string[] = [];
          page.on("request", (request) => requests.push(request.url()));
          page.on("worker", (worker) => workers.push(worker.url()));
          page.on("pageerror", (error) => errors.push(error.message));
          await page.goto(
            `/tests/fixtures/cooling-tower-schematic.html?rule=${rule}&units=${units}&theme=${theme}`,
          );
          const viewer = page.getByRole("region", {
            name: "Cooling-tower diagram viewer",
            exact: true,
          });
          await expect(viewer).toBeVisible();
          await expect(page.locator(".tower-water")).toHaveCount(1);
          await expect(page.locator(".tower-weather")).toHaveCount(1);
          await expect(page.locator(".tower-evidence")).toHaveCount(
            rule === "CW-OPT-1" ? 5 : 6,
          );
          const bindings = intake.bindings.filter(
            (b) =>
              rule !== "CW-OPT-1" ||
              b.sourceRole !== "cooling_tower_fan_command",
          );
          await expect(page.locator("button[data-role]")).toHaveCount(
            bindings.length,
          );
          for (const binding of bindings) {
            const button = page.locator(`button[data-role="${binding.name}"]`);
            await expect(button.locator("xpath=ancestor::tr/td")).toHaveText(
              units === "source" ? binding.sourceUnit : binding.siPreviewUnit,
            );
            await button.focus();
            await page.keyboard.press("Enter");
            await expect(button).toHaveAttribute("aria-pressed", "true");
            await expect(viewer.locator(".point-highlighted")).toHaveCount(1);
            await expect(
              viewer.locator(`[data-point-role="${binding.name}"]`),
            ).toHaveClass(/point-highlighted/);
            await expect(page.getByRole("status")).toHaveText(
              `Highlighted local binding: ${binding.name}`,
            );
            await page.keyboard.press("Space");
            await expect(button).toHaveAttribute("aria-pressed", "false");
          }
          await page.locator("button[data-role]").first().click();
          await page
            .getByRole("button", { name: "Clear role highlight", exact: true })
            .click();
          await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
          await viewer.focus();
          if (width === 390) {
            await page.keyboard.press("ArrowRight");
            await expect
              .poll(() => viewer.evaluate((e) => e.scrollLeft))
              .toBeGreaterThan(0);
          }
          const geometry = await viewer.evaluate((element) => {
            const svg = element.querySelector("svg")!,
              box = svg.viewBox.baseVal;
            const texts = [...svg.querySelectorAll("text")].map((text) => {
              const b = text.getBBox(),
                m = svg
                  .getScreenCTM()!
                  .inverse()
                  .multiply(text.getScreenCTM()!);
              const p = [
                [b.x, b.y],
                [b.x + b.width, b.y],
                [b.x, b.y + b.height],
                [b.x + b.width, b.y + b.height],
              ].map(([x, y]) => new DOMPoint(x, y).matrixTransform(m));
              return {
                text: text.textContent,
                x: Math.min(...p.map((v) => v.x)),
                y: Math.min(...p.map((v) => v.y)),
                right: Math.max(...p.map((v) => v.x)),
                bottom: Math.max(...p.map((v) => v.y)),
              };
            });
            return {
              texts,
              clipped: texts.filter(
                (t) =>
                  t.x < box.x ||
                  t.y < box.y ||
                  t.right > box.x + box.width ||
                  t.bottom > box.y + box.height,
              ),
              overlaps: texts.flatMap((a, i) =>
                texts
                  .slice(i + 1)
                  .filter(
                    (b) =>
                      a.x < b.right &&
                      a.right > b.x &&
                      a.y < b.bottom &&
                      a.bottom > b.y,
                  )
                  .map((b) => [a.text, b.text]),
              ),
            };
          });
          expect(geometry.clipped).toEqual([]);
          expect(geometry.overlaps).toEqual([]);
          await page
            .getByText("Cooling-tower diagram as text", { exact: true })
            .click();
          await expect(page.locator("details")).toContainText(
            "Weather is not a tower-mounted sensor or hydraulic port",
          );
          expect(
            (await new AxeBuilder({ page }).include("main").analyze())
              .violations,
          ).toEqual([]);
          expect(workers).toEqual([]);
          expect(errors).toEqual([]);
          expect(
            requests.filter(
              (url) =>
                url.includes(".wasm") ||
                !url.startsWith("http://127.0.0.1:4366/"),
            ),
          ).toEqual([]);
          await info.attach("geometry", {
            body: JSON.stringify(geometry),
            contentType: "application/json",
          });
          await info.attach("network", {
            body: JSON.stringify({ requests, workers, errors }),
            contentType: "application/json",
          });
          await page.screenshot({
            path: info.outputPath("cooling-tower.png"),
            fullPage: true,
          });
        });
      }
