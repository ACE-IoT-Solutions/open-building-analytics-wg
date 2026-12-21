import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import type { Catalog } from "../src/lib/catalog";

test("G36 variants link all fifteen pinned OCL codes with comparison limits", async ({
  page,
}) => {
  const commit = "48bc61c112ee0a5dce28d7001727e3bc7f875735";
  for (let number = 1; number <= 15; number += 1) {
    const card = `g36.mzvav.fc${String(number).padStart(2, "0")}`;
    const code = `AHU-${String(number).padStart(4, "0")}`;
    await page.goto(`/#rules/${card}`);
    const variants = page.getByRole("region", { name: "Rule variants" });
    const reference = variants.getByRole("link", {
      name: new RegExp(`Open Control Library ${code}:`),
    });
    await expect(reference.first()).toBeVisible();
    for (const link of await reference.all()) {
      await expect(link).toHaveAttribute(
        "href",
        `https://github.com/jscott3201/open-control-library/blob/${commit}/faults/ahu/${code}/card.md`,
      );
    }
    await expect(
      variants.getByRole("link", { name: card, exact: true }).first(),
    ).toHaveAttribute("href", `#rules/${card}`);
    await expect(variants).toContainText("no numerical equivalence");
    if (number === 4)
      await expect(variants).toContainText("host sample interval");
    if (number === 6)
      await expect(variants).toContainText("configurable constant fraction");
    if (number === 14 || number === 15)
      await expect(variants).toContainText("measured air path can differ");
  }
});

test("library facets combine and reset using real catalog metadata", async ({
  page,
  request,
}) => {
  const catalog = (await (await request.get("/rules.json")).json()) as Catalog;
  const first = catalog.rules.find(
    (rule) => rule.verifiedLanguages.length > 0 && rule.faultIdeas.length > 0,
  );
  if (!first)
    throw new Error(
      "A real verified rule with fault-idea metadata is required",
    );
  await page.goto("/#rules");
  await expect(page.locator(".catalog-cards article")).toHaveCount(
    catalog.rules.length,
  );
  await page.getByLabel("Family", { exact: true }).selectOption(first.family);
  await page
    .getByLabel("Equipment", { exact: true })
    .selectOption(first.equipmentConceptIds[0]);
  await page
    .getByLabel("Category", { exact: true })
    .selectOption(first.category);
  await page
    .getByLabel("Point requirement", { exact: true })
    .selectOption(
      first.pointRequirements.find((row) => row.role === first.requiredRoles[0])
        ?.pointClass || first.requiredRoles[0],
    );
  await page
    .getByLabel("Review status", { exact: true })
    .selectOption(first.status);
  await page
    .getByLabel("Vector-verified language", { exact: true })
    .selectOption(first.verifiedLanguages[0]);
  await page
    .getByLabel("Fault idea", { exact: true })
    .selectOption(first.faultIdeas[0]);
  await expect(page.locator(`[data-rule-id="${first.id}"]`)).toBeVisible();
  await page
    .getByLabel("Find a rule", { exact: true })
    .fill("no_matching_metadata_012345");
  await expect(page.locator(".catalog-cards article")).toHaveCount(0);
  await page.getByRole("button", { name: "Reset filters and columns" }).click();
  await expect(page.locator(".catalog-cards article")).toHaveCount(
    catalog.rules.length,
  );
  const unavailable = catalog.languages.find(
    (name) =>
      !catalog.rules.some((rule) => rule.verifiedLanguages.includes(name)),
  );
  if (unavailable) {
    await page
      .getByLabel("Vector-verified language", { exact: true })
      .selectOption(unavailable);
    await expect(page.locator(".catalog-cards article")).toHaveCount(0);
  }
});

test("column checklist matches names only and keeps qualification limits visible", async ({
  page,
  request,
}) => {
  const catalog = (await (await request.get("/rules.json")).json()) as Catalog;
  const target = catalog.rules
    .filter((rule) => rule.relatedInputs?.headerMatchSufficient !== false)
    .sort((a, b) => a.requiredRoles.length - b.requiredRoles.length)[0];
  await page.goto("/#rules");
  await page
    .getByText("Which declared columns do I have?", { exact: true })
    .click();
  await expect(page.locator("#column-scope")).toContainText(
    "does not establish qualified equipment bindings, units, fan proof, operating state, complete windows or an assessment",
  );
  await page
    .getByLabel(
      "Show only cards whose required history columns can be matched",
      {
        exact: true,
      },
    )
    .check();
  await expect(page.locator(".catalog-cards article")).toHaveCount(0);
  for (const name of target.requiredRoles) {
    await page.locator(`input[type="checkbox"][value="${name}"]`).check();
  }
  const expected = catalog.rules.filter(
    (rule) =>
      rule.relatedInputs?.headerMatchSufficient !== false &&
      rule.requiredRoles.every((name) => target.requiredRoles.includes(name)),
  );
  await expect(page.locator(".catalog-cards article")).toHaveCount(
    expected.length,
  );
  await expect(
    page.locator(`[data-rule-id="${target.id}"] .column-result`),
  ).toContainText("qualified bindings and usable evidence still need checking");
});

test("actual family guides and every rule deep link remain reachable", async ({
  page,
  request,
}) => {
  const catalog = (await (await request.get("/rules.json")).json()) as Catalog;
  for (const family of catalog.families) {
    await page.goto(`/#families/${family.id}`);
    await expect(
      page.getByRole("heading", { level: 1, name: family.title }),
    ).toBeVisible();
    await expect(page.locator(".catalog-cards article")).toHaveCount(
      family.ruleIds.length,
    );
    await expect(
      page.getByText(family.limits[0], { exact: true }),
    ).toBeVisible();
  }
  for (const rule of catalog.rules) {
    await page.goto(`/` + rule.links.page);
    await expect(
      page.getByRole("heading", { level: 1, name: rule.title, exact: true }),
    ).toBeVisible();
    await expect(page.getByRole("alert")).toHaveCount(0);
  }
});

for (const route of ["#rules", "#rules/g36.mzvav.fc01"]) {
  test(`skip link preserves route and moves keyboard focus on ${route}`, async ({
    page,
  }) => {
    await page.goto("/" + route);
    await page.keyboard.press("Tab");
    const skip = page.getByRole("link", {
      name: "Skip to content",
      exact: true,
    });
    await expect(skip).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.locator("main")).toBeFocused();
    expect(new URL(page.url()).hash).toBe(route);
    await expect(
      page.getByText("This section is still being authored.", { exact: false }),
    ).toHaveCount(0);
  });
}

test("200 synthetic catalog records filter and paint promptly", async ({
  page,
  request,
}) => {
  const catalog = (await (await request.get("/rules.json")).json()) as Catalog;
  catalog.rules = Array.from({ length: 200 }, (_, index) => ({
    ...catalog.rules[index % catalog.rules.length],
    id: `fixture.rule.${index}`,
    title: `Synthetic metadata ${index}`,
  }));
  await page.route("**/rules.json*", (route) =>
    route.fulfill({ json: catalog }),
  );
  await page.goto("/#rules");
  await expect(page.locator(".catalog-cards article")).toHaveCount(200);
  const milliseconds = await page.evaluate(async () => {
    const input = document.querySelector<HTMLInputElement>(
      'input[type="search"]',
    )!;
    const start = performance.now();
    input.value = "fixture.rule.199";
    input.dispatchEvent(new Event("input", { bubbles: true }));
    await new Promise<void>((resolve) =>
      requestAnimationFrame(() => resolve()),
    );
    if (document.querySelectorAll(".catalog-cards article").length !== 1)
      throw new Error("Metadata filter has not painted");
    return performance.now() - start;
  });
  expect(milliseconds).toBeLessThan(100);
  await expect(page.locator('[data-rule-id="fixture.rule.199"]')).toBeVisible();
});

test("mobile catalog and family page fit 390px with wider fonts and keyboard controls", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/#rules");
  await page.addStyleTag({
    content: "body{font-family:Arial,sans-serif;font-size:18px}",
  });
  await page.getByLabel("Find a rule", { exact: true }).focus();
  await page.keyboard.type("pressure");
  await expect(page.locator(".catalog-cards article")).not.toHaveCount(0);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.getByRole("button", { name: "Reset filters and columns" }).click();
  await page
    .getByText("Which declared columns do I have?", { exact: true })
    .click();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  const issues = (await new AxeBuilder({ page }).analyze()).violations.filter(
    (item) => ["serious", "critical"].includes(item.impact || ""),
  );
  expect(issues).toEqual([]);
  await page.goto("/#families/g36.mzvav");
  await page.getByLabel("Theme", { exact: true }).selectOption("light");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
});
