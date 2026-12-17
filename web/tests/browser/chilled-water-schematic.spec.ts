/** Static proposal, registered-card and full-route publication checks; no fault evaluation. */
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
const proposal = JSON.parse(
  readFileSync(
    new URL(
      "../../../docs/evidence/chw1-public-facade-development-20261216/roles-amended.json",
      import.meta.url,
    ),
    "utf8",
  ),
) as {
  unregistered: boolean;
  roles: { canonicalRole: string; sourceUnit: string; canonicalUnit: string }[];
};
for (const units of ["source", "canonical"])
  for (const theme of ["dark", "light"])
    for (const width of [1440, 390]) {
      test(`${units} ${theme} ${width}: proposed bindings remain readable and selectable`, async ({
        page,
      }, info) => {
        expect(proposal.unregistered).toBe(true);
        await page.setViewportSize({ width, height: 1000 });
        const requests: string[] = [],
          workers: string[] = [];
        page.on("request", (request) => requests.push(request.url()));
        page.on("worker", (worker) => workers.push(worker.url()));
        await page.goto(
          `/tests/fixtures/chilled-water-schematic.html?units=${units}&theme=${theme}`,
        );
        const viewer = page.getByRole("region", {
          name: "Chilled-water diagram viewer",
          exact: true,
        });
        await expect(viewer).toBeVisible();
        await expect(viewer.locator(".temperature-station")).toHaveCount(2);
        await expect(viewer.locator(".logical-evidence")).toHaveCount(7);
        await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        const buttons = page.locator("button[data-role]");
        await expect(buttons).toHaveCount(9);
        for (const role of proposal.roles) {
          const button = page.locator(
            `button[data-role="${role.canonicalRole}"]`,
          );
          await expect(button.locator("xpath=ancestor::tr/td")).toHaveText(
            units === "source" ? role.sourceUnit : role.canonicalUnit,
          );
          await button.focus();
          await page.keyboard.press("Enter");
          await expect(button).toHaveAttribute("aria-pressed", "true");
          await expect(viewer.locator(".point-highlighted")).toHaveCount(1);
          await expect(
            viewer.locator(`[data-point-role="${role.canonicalRole}"]`),
          ).toHaveClass(/point-highlighted/);
          await page.keyboard.press("Space");
          await expect(button).toHaveAttribute("aria-pressed", "false");
          await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        }
        await buttons.first().click();
        await page
          .getByRole("button", { name: "Clear role highlight", exact: true })
          .focus();
        await page.keyboard.press("Enter");
        await expect(viewer.locator(".point-highlighted")).toHaveCount(0);
        const geometry = await page.evaluate(() => {
          const svg = document.querySelector(
              ".chilled-scroll svg",
            ) as SVGSVGElement,
            box = svg.viewBox.baseVal;
          const texts = [...svg.querySelectorAll("text")].map((text) => {
            const b = text.getBBox(),
              matrix = svg
                .getScreenCTM()!
                .inverse()
                .multiply(text.getScreenCTM()!);
            const corners = [
              [b.x, b.y],
              [b.x + b.width, b.y],
              [b.x, b.y + b.height],
              [b.x + b.width, b.y + b.height],
            ].map(([x, y]) => new DOMPoint(x, y).matrixTransform(matrix));
            return {
              text: text.textContent,
              x: Math.min(...corners.map((p) => p.x)),
              y: Math.min(...corners.map((p) => p.y)),
              right: Math.max(...corners.map((p) => p.x)),
              bottom: Math.max(...corners.map((p) => p.y)),
            };
          });
          const clipped = texts.filter(
            (b) =>
              b.x < box.x ||
              b.y < box.y ||
              b.right > box.x + box.width ||
              b.bottom > box.y + box.height,
          );
          const overlaps = texts.flatMap((a, i) =>
            texts
              .slice(i + 1)
              .filter(
                (b) =>
                  a.x < b.right &&
                  b.x < a.right &&
                  a.y < b.bottom &&
                  b.y < a.bottom,
              )
              .map((b) => [a.text, b.text]),
          );
          const ids = [...document.querySelectorAll("[id]")].map((el) => el.id);
          return {
            clipped,
            overlaps,
            duplicateIds: ids.filter((id, i) => ids.indexOf(id) !== i),
            pageOverflow: document.documentElement.scrollWidth > innerWidth,
            viewerOverflow:
              svg.parentElement!.scrollWidth > svg.parentElement!.clientWidth,
          };
        });
        expect(geometry.clipped).toEqual([]);
        expect(geometry.overlaps).toEqual([]);
        expect(geometry.duplicateIds).toEqual([]);
        expect(geometry.pageOverflow).toBe(false);
        expect(geometry.viewerOverflow).toBe(width === 390);
        if (width === 390) {
          await viewer.focus();
          await page.keyboard.press("ArrowRight");
          await expect
            .poll(() => viewer.evaluate((el) => el.scrollLeft))
            .toBeGreaterThan(0);
        }
        await page
          .getByText("Chilled-water diagram as text", { exact: true })
          .click();
        await expect(page.locator("details")).toContainText(
          "Synthetic fixture: supply and return temperatures share one explicitly declared analysis boundary",
        );
        expect(
          (await new AxeBuilder({ page }).include("main").analyze()).violations,
        ).toEqual([]);
        expect(workers).toEqual([]);
        expect(
          requests.filter(
            (url) =>
              url.includes(".wasm") ||
              !url.startsWith("http://127.0.0.1:4364/"),
          ),
        ).toEqual([]);
        await page.screenshot({
          path: info.outputPath("chilled-water.png"),
          fullPage: true,
        });
        await info.attach("geometry", {
          body: JSON.stringify(geometry),
          contentType: "application/json",
        });
        await info.attach("network", {
          body: JSON.stringify({ requests, workers }),
          contentType: "application/json",
        });
      });
    }

for (const [width, theme] of [
  [1440, "dark"],
  [390, "light"],
] as const) {
  test(`registered card ${width} ${theme}: actual water context and canonical role selection`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 1000 });
    const workers: string[] = [];
    page.on("worker", (worker) => workers.push(worker.url()));
    await page.goto(
      `/tests/fixtures/chilled-water-schematic.html?registered=true&theme=${theme}`,
    );
    const context = page.getByRole("region", {
      name: "Chilled-water measurement context",
      exact: true,
    });
    await expect(context).toBeVisible();
    await expect(page.locator(".ahu-schematic")).toHaveCount(0);
    await expect(
      page.getByText("Proposed contract only:", { exact: false }),
    ).toHaveCount(0);
    const buttons = context.locator("button[data-role]");
    await expect(buttons).toHaveCount(9);
    for (const role of proposal.roles) {
      const button = context.locator(
        `button[data-role="${role.canonicalRole}"]`,
      );
      await expect(button.locator("xpath=ancestor::tr/td")).toHaveText(
        role.canonicalUnit,
      );
      await button.focus();
      await page.keyboard.press("Enter");
      await expect(
        context.locator(`[data-point-role="${role.canonicalRole}"]`),
      ).toHaveClass(/point-highlighted/);
      await expect(context.getByRole("status")).toContainText(
        `Highlighted binding: ${role.canonicalRole}`,
      );
      await page.keyboard.press("Space");
      await expect(context.locator(".point-highlighted")).toHaveCount(0);
    }
    expect(
      (await new AxeBuilder({ page }).include("article").analyze()).violations,
    ).toEqual([]);
    expect(workers).toEqual([]);
  });
}

for (const [width, theme] of [
  [1440, "dark"],
  [390, "light"],
] as const) {
  test(`full CHW rule route ${width} ${theme}: literal corpus and source diagrams`, async ({
    page,
  }, info) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.addInitScript(
      (value) => localStorage.setItem("oba-theme", value),
      theme,
    );
    await page.setViewportSize({ width, height: 1000 });
    await page.goto("/#rules/openfdd.chw-1");
    await expect(page.getByRole("heading", { level: 1 })).toContainText(
      "Open-FDD CHW-1",
    );
    const cases = page.getByRole("region", {
      name: "Literal chilled-water source cases",
    });
    await expect(cases.locator("li")).toHaveCount(66);
    await expect(cases.locator("a[download]")).toHaveCount(198);
    await expect(
      page.getByRole("region", {
        name: "Chilled-water logic diagram",
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("region", {
        name: "Chilled-water timing diagram",
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("region", {
        name: "Chilled-water diagram viewer",
        exact: true,
      }),
    ).toBeVisible();
    await expect(page.locator(".temperature-station")).toHaveCount(2);
    await expect(page.getByText("Golden vectors", { exact: true })).toHaveCount(
      0,
    );
    await expect(
      page.getByText("Aggregate coverage is not a sensor", { exact: false }),
    ).toBeVisible();
    if (width === 1440) {
      for (const link of await cases.locator("a[download]").all()) {
        const href = (await link.getAttribute("href"))!;
        const response = await page.request.get(href);
        expect(response.ok(), href).toBe(true);
        const original = readFileSync(
          new URL(
            `../../../rules/openfdd/chw-1/native-vectors/${href.split("/native/")[1]}`,
            import.meta.url,
          ),
        );
        const body = await response.body();
        expect(body, href).toEqual(original);
        await info.attach(href.split("/native/")[1].replaceAll("/", "-"), {
          body,
          contentType: "application/json",
        });
      }
    }
    expect(errors).toEqual([]);
    const axe = await new AxeBuilder({ page })
      .include('[aria-labelledby="chw-source-cases"]')
      .include(".logic-scroll")
      .include(".chilled-scroll")
      .analyze();
    expect(axe.violations).toEqual([]);
    await page.screenshot({
      path: info.outputPath("full-chw-rule.png"),
      fullPage: true,
    });
  });
}
