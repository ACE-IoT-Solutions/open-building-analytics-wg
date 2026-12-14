import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
test.use({ permissions: ["clipboard-read", "clipboard-write"] });
const ruleId = "g36.mzvav.fc06";
const card = JSON.parse(
  readFileSync(resolve(`src/data/generated/rule-${ruleId}.json`), "utf8"),
);
const source = readFileSync(
  resolve("..", card.implementations.cdl.path),
  "utf8",
);
const assetPattern = "**/implementation-code/*.json";
const panel = (page: import("@playwright/test").Page) =>
  page.locator("#code-panel");

test("default page and playground preload no CDL source; keyboard tab fetches exact full source once under mount", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (request) => {
    if (request.url().includes("/implementation-code/"))
      requests.push(request.url());
  });
  await page.goto(`./#rules/${ruleId}`);
  await expect(
    panel(page).getByRole("button", { name: "Copy code", exact: true }),
  ).toBeVisible();
  expect(requests).toEqual([]);
  await page.goto("./#playground");
  await expect(
    page.getByRole("heading", { name: /playground/i }),
  ).toBeVisible();
  expect(requests).toEqual([]);
  await page.goto(`./#rules/${ruleId}`);
  await page.getByRole("tab", { name: "python", exact: true }).focus();
  await page.keyboard.press("End");
  await expect(
    page.getByRole("tab", { name: "cdl", exact: true }),
  ).toBeFocused();
  await expect(panel(page)).toContainText("JSON preview: 200 of");
  expect(requests).toEqual([
    new URL(card.codeAssets.cdl.path, page.url().split("#")[0]).href,
  ]);
  expect(await panel(page).locator(".line").count()).toBe(200);
  await panel(page)
    .getByRole("button", { name: "Copy code", exact: true })
    .click();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
    source,
  );
  await expect(
    panel(page).getByRole("link", { name: "Repository file" }),
  ).toHaveAttribute(
    "href",
    new RegExp(card.implementations.cdl.path.replaceAll(".", "\\.")),
  );
  await page.getByRole("tab", { name: "python", exact: true }).click();
  await page.getByRole("tab", { name: "cdl", exact: true }).click();
  await expect(panel(page)).toContainText("JSON preview:");
  expect(requests).toHaveLength(1);
});

test("missing and corrupt deferred source show recoverable errors without a copy button", async ({
  page,
}) => {
  let mode = "missing";
  await page.route(assetPattern, (route) =>
    mode === "missing"
      ? route.fulfill({ status: 404, body: "missing" })
      : mode === "corrupt"
        ? route.fulfill({
            contentType: "application/json",
            body: '{"previewHtml":"<img src=x onerror=alert(1)>"}',
          })
        : route.continue(),
  );
  await page.goto(`./#rules/${ruleId}`);
  await page.getByRole("tab", { name: "cdl", exact: true }).click();
  await expect(panel(page).getByRole("alert")).toContainText("unavailable");
  await expect(
    panel(page).getByRole("button", { name: "Copy code", exact: true }),
  ).toHaveCount(0);
  mode = "corrupt";
  await panel(page).getByRole("button", { name: "Retry source" }).click();
  await expect(panel(page).getByRole("alert")).toContainText(
    "could not be verified",
  );
  expect(await panel(page).locator("img").count()).toBe(0);
  mode = "valid";
  await panel(page).getByRole("button", { name: "Retry source" }).click();
  await expect(panel(page)).toContainText("JSON preview:");
});

test("late CDL response cannot replace Python source after a tab change", async ({
  page,
}) => {
  let release!: () => void;
  let requested!: () => void;
  const waiting = new Promise<void>((resolve) => {
    release = resolve;
  });
  const started = new Promise<void>((resolve) => {
    requested = resolve;
  });
  await page.route(assetPattern, async (route) => {
    requested();
    await waiting;
    await route.continue();
  });
  await page.goto(`./#rules/${ruleId}`);
  await page.getByRole("tab", { name: "cdl", exact: true }).click();
  await started;
  await expect(panel(page)).toContainText("Loading complete CDL source");
  await page.getByRole("tab", { name: "python", exact: true }).click();
  release();
  await panel(page)
    .getByRole("button", { name: "Copy code", exact: true })
    .click();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
    card.code.python,
  );
  await expect(panel(page)).not.toContainText("JSON preview:");
});

test("read-only implementation gap remains honest and performs no source request", async ({
  page,
}) => {
  // Presentation-only gap fixture. No conformance or implementation capability is fabricated.
  const gap = structuredClone(card);
  delete gap.codeAssets.cdl;
  gap.implementations.cdl = {
    status: "not_implemented",
    path: null,
    reason: "Test-only unavailable source fixture",
  };
  let requests = 0;
  page.on("request", (request) => {
    if (request.url().includes("/implementation-code/")) requests++;
  });
  await page.route(/\/assets\/rule-g36\.mzvav\.fc06-[^/]+\.js$/, (route) =>
    route.fulfill({
      contentType: "application/javascript",
      body: `export default ${JSON.stringify(gap)};`,
    }),
  );
  await page.goto(`./#rules/${ruleId}`);
  await page.getByRole("tab", { name: "cdl", exact: true }).click();
  await expect(panel(page)).toContainText(
    "Test-only unavailable source fixture",
  );
  await expect(
    panel(page).getByRole("button", { name: "Copy code", exact: true }),
  ).toHaveCount(0);
  await expect(
    panel(page).getByRole("link", { name: "Repository file" }),
  ).toHaveCount(0);
  expect(requests).toBe(0);
});

test("bounded source preview is keyboard accessible and fits mobile viewport", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`./#rules/${ruleId}`);
  await page.getByRole("tab", { name: "cdl", exact: true }).click();
  await expect(panel(page)).toContainText("JSON preview:");
  await expect(
    panel(page).getByRole("button", { name: "Copy code", exact: true }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  const preview = panel(page).getByRole("region", {
    name: "Implementation source preview",
  });
  await preview.focus();
  await page.keyboard.press("PageDown");
  await expect
    .poll(() => preview.evaluate((element) => element.scrollTop))
    .toBeGreaterThan(0);
  expect(
    (await new AxeBuilder({ page }).include("#code-panel").analyze())
      .violations,
  ).toEqual([]);
});

test("a source reference cannot bind a different implementation path", async ({
  page,
}) => {
  const mismatch = structuredClone(card);
  mismatch.codeAssets.cdl.sourcePath = "packages/cdl/other.jsonld";
  let requests = 0;
  page.on("request", (request) => {
    if (request.url().includes("/implementation-code/")) requests++;
  });
  await page.route(/\/assets\/rule-g36\.mzvav\.fc06-[^/]+\.js$/, (route) =>
    route.fulfill({
      contentType: "application/javascript",
      body: `export default ${JSON.stringify(mismatch)};`,
    }),
  );
  await page.goto(`./#rules/${ruleId}`);
  await page.getByRole("tab", { name: "cdl", exact: true }).click();
  await expect(panel(page).getByRole("alert")).toContainText(
    "does not match this rule",
  );
  await expect(
    panel(page).getByRole("button", { name: "Copy code", exact: true }),
  ).toHaveCount(0);
  expect(requests).toBe(0);
});

test("same-id same-SHA component reuse invalidates changed paths and all descriptor metadata", async ({
  page,
}) => {
  const { mountSourceFixture } = await import("./component-fixture");
  const cleanup = await mountSourceFixture(page, card);
  try {
    await page.goto("./__source-fixture/index.html");
    await expect(page.getByText(/JSON preview:/)).toBeVisible();
    const replacements = [
      { implementationPath: "packages/cdl/other.jsonld" },
      { schemaVersion: 2 },
      { language: "python" },
      { path: "implementation-code/other.json" },
      { sourcePath: "packages/cdl/other.jsonld" },
      { bytes: card.codeAssets.cdl.bytes + 1 },
      { sourceBytes: card.codeAssets.cdl.sourceBytes + 1 },
      { lineCount: card.codeAssets.cdl.lineCount + 1 },
      { previewLineCount: 199 },
    ];
    async function replace(value: unknown) {
      await page.evaluate(
        (replacement) =>
          (
            window as Window & {
              replaceSourceRule: (rule: unknown) => Promise<void>;
            }
          ).replaceSourceRule(replacement),
        value,
      );
    }
    for (const replacement of replacements) {
      const next = structuredClone(card);
      if ("implementationPath" in replacement)
        next.implementations.cdl.path = replacement.implementationPath;
      else Object.assign(next.codeAssets.cdl, replacement);
      expect(next.id).toBe(card.id);
      expect(next.codeAssets.cdl.sha256).toBe(card.codeAssets.cdl.sha256);
      await replace(next);
      await expect(page.getByRole("alert")).toBeVisible();
      await expect(
        page.getByRole("button", { name: "Copy code", exact: true }),
      ).toHaveCount(0);
      await expect(page.getByText(/JSON preview:/)).toHaveCount(0);
      await replace(structuredClone(card));
      await expect(
        page.getByRole("button", { name: "Copy code", exact: true }),
      ).toBeVisible();
    }
  } finally {
    cleanup();
  }
});
