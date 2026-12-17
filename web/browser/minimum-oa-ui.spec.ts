/* eslint-disable @typescript-eslint/no-explicit-any -- Captured wire ledgers retain unprojected native and host protocol shapes. */
/** Actual UI protocol/download/lifecycle checks; injected host error is mechanics only. */
import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import assert from "node:assert/strict";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { healthy, rule, source } from "./minimum-oa-fixtures";
const output = process.env.OA_BROWSER_PROOF!;
async function open(page: Page) {
  await page.addInitScript(() => {
    const Original = window.Worker,
      fetchOriginal = window.fetch;
    (window as any).__oaWorkers = [];
    (window as any).__oaEvents = [];
    const record = (value: unknown) => (window as any).__oaEvents.push(value);
    window.fetch = (...args) => {
      record({ kind: "fetch", url: String(args[0]) });
      return fetchOriginal(...args);
    };
    window.Worker = class extends Original {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        if (String(url).includes("minimumOA"))
          (window as any).__oaWorkers.push(this);
        record({ kind: "worker", url: String(url) });
        this.addEventListener("message", (e) =>
          record({ kind: "reply", data: e.data }),
        );
      }
      postMessage(data: any) {
        if ((window as any).__oaWorkers.includes(this))
          record({ kind: "post", data });
        super.postMessage(data);
      }
      terminate() {
        if ((window as any).__oaWorkers.includes(this))
          record({ kind: "terminate" });
        super.terminate();
      }
    };
  });
  await page.goto("./#rules/" + rule);
  const workspace = page.getByRole("region", {
    name: "Outdoor-air aggregate native example",
    exact: true,
  });
  // The section's explicit aria-label establishes its region landmark.
  await expect(workspace).toBeVisible();
  return workspace;
}
async function runHealthy(page: Page) {
  await page
    .getByLabel("Complete request JSON", { exact: true })
    .fill(healthy.request);
  await page
    .getByRole("button", { name: "Evaluate aggregate", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Native aggregate", exact: true }),
  ).toBeVisible();
  const raw = await page
    .locator('section[aria-label="Outdoor-air aggregate native example"] pre')
    .innerText();
  assert.deepStrictEqual(JSON.parse(raw), healthy.expected);
  return raw;
}
async function download(page: Page, name: string, filename: string) {
  const waiting = page.waitForEvent("download");
  await page.getByRole("button", { name, exact: true }).click();
  const item = await waiting;
  const file = join(output, filename);
  await item.saveAs(file);
  return readFileSync(file);
}
test("UI lazy preflight, original links, both exact downloads, edit/clear and keyboard/accessibility", async ({
  page,
  request,
}) => {
  mkdirSync(output, { recursive: true });
  await open(page);
  expect(await page.evaluate(() => (window as any).__oaWorkers.length)).toBe(0);
  await page
    .getByRole("button", { name: "Load 101 original hand cases", exact: true })
    .click();
  const select = page.getByRole("combobox", {
    name: "Original case",
    exact: true,
  });
  await expect(select.locator("option")).toHaveCount(102);
  await select.selectOption(healthy.id);
  await expect(
    page.getByLabel("Complete request JSON", { exact: true }),
  ).toHaveValue(healthy.request);
  const events = await page.evaluate(() => (window as any).__oaEvents);
  const fetchIndex = events.findIndex(
    (e: any) => e.kind === "fetch" && e.url.includes("minimum-oa/index.json"),
  );
  const bootReply = events.findIndex(
    (e: any) => e.kind === "reply" && e.data.result?.ready === true,
  );
  assert(
    bootReply >= 0 && fetchIndex > bootReply,
    "index fetch must follow actual native boot",
  );
  for (const [kind, path] of [
    ["case", healthy.casePath],
    ["request", healthy.requestPath],
    ["expected", healthy.expectedPath],
  ]) {
    const response = await request.get(
      "/minimum-oa/cases/" + healthy.id.slice(4) + "/" + kind + ".json",
    );
    assert.equal(response.status(), 200);
    assert.deepStrictEqual(
      await response.body(),
      readFileSync(join(source, path)),
    );
  }
  await page
    .getByRole("button", { name: "Evaluate aggregate", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Native aggregate", exact: true }),
  ).toBeVisible();
  const raw = await page
    .locator('section[aria-label="Outdoor-air aggregate native example"] pre')
    .innerText();
  assert.deepStrictEqual(JSON.parse(raw), healthy.expected);
  assert.deepStrictEqual(
    await download(page, "Download exact request", "ui-original-request.bin"),
    Buffer.from(healthy.request),
  );
  assert.deepStrictEqual(
    await download(page, "Download native response", "ui-native-response.json"),
    Buffer.from(raw),
  );
  const violations = (
    await new AxeBuilder({ page })
      .include('section[aria-label="Outdoor-air aggregate native example"]')
      .analyze()
  ).violations;
  writeFileSync(
    join(output, "ui-axe.json"),
    JSON.stringify(violations, null, 2) + "\n",
  );
  expect(violations).toEqual([]);
  await page.locator("input[type=file]").focus();
  await page.keyboard.press("Tab");
  expect(
    await page
      .getByLabel("Complete request JSON", { exact: true })
      .evaluate((el) => el === document.activeElement),
  ).toBe(true);
  await page
    .getByLabel("Complete request JSON", { exact: true })
    .fill(healthy.request + " ");
  await expect(
    page.getByRole("button", { name: "Download native response", exact: true }),
  ).toHaveCount(0);
  await page
    .getByRole("button", { name: "Clear request and result", exact: true })
    .click();
  await expect(
    page.getByLabel("Complete request JSON", { exact: true }),
  ).toHaveValue("");
  writeFileSync(
    join(output, "ui-ledger.json"),
    JSON.stringify(
      await page.evaluate(() => (window as any).__oaEvents),
      null,
      2,
    ) + "\n",
  );
});
test("literal UTF8/NUL upload and malformed bytes remain exact native requests", async ({
  page,
}) => {
  await open(page);
  for (const [name, bytes] of [
    ["healthy.json", Buffer.from(healthy.request)],
    ["invalid-utf8.json", Buffer.from([255])],
    ["raw-nul.json", Buffer.from([123, 0, 125])],
  ] as const) {
    await page
      .locator("input[type=file]")
      .setInputFiles({ name, mimeType: "application/json", buffer: bytes });
    await page
      .getByRole("button", { name: "Evaluate aggregate", exact: true })
      .click();
    await expect(
      page.locator(
        'section[aria-label="Outdoor-air aggregate native example"] pre',
      ),
    ).toBeVisible();
    const raw = await page
      .locator('section[aria-label="Outdoor-air aggregate native example"] pre')
      .innerText();
    if (name === "healthy.json")
      assert.deepStrictEqual(JSON.parse(raw), healthy.expected);
    else expect(JSON.parse(raw).error.code).toBe("strict_json");
    assert.deepStrictEqual(
      await download(page, "Download exact request", name + ".download"),
      bytes,
    );
    writeFileSync(join(output, name + ".native.json"), raw);
  }
});
test("unmount terminates owner; delayed RPC error kills newer owner; explicit action recovers", async ({
  page,
}) => {
  await open(page);
  await runHealthy(page);
  await page.goto("./#rules/openfdd.ahu-ducthi");
  await expect(
    page.getByRole("region", {
      name: "Outdoor-air aggregate native example",
      exact: true,
    }),
  ).toHaveCount(0);
  expect(
    await page.evaluate(
      () =>
        (window as any).__oaEvents.filter((e: any) => e.kind === "terminate")
          .length,
    ),
  ).toBe(1);
  await page.goto("./#rules/" + rule);
  await runHealthy(page);
  // Native RPCerror envelope is injected as a host lifecycle fault, not scientific evidence.
  await page.evaluate(() =>
    (window as any).__oaWorkers.at(-1).dispatchEvent(
      new MessageEvent("message", {
        data: {
          id: -99,
          error: {
            code: "delayed_fixture",
            message: "host lifecycle fixture",
          },
        },
      }),
    ),
  );
  await expect(
    page.getByRole("button", { name: "Download native response", exact: true }),
  ).toHaveCount(0);
  expect(
    await page.evaluate(
      () =>
        (window as any).__oaEvents.filter((e: any) => e.kind === "terminate")
          .length,
    ),
  ).toBe(2);
  await runHealthy(page);
  expect(await page.evaluate(() => (window as any).__oaWorkers.length)).toBe(3);
  writeFileSync(
    join(output, "lifecycle-ledger.json"),
    JSON.stringify(
      await page.evaluate(() => (window as any).__oaEvents),
      null,
      2,
    ) + "\n",
  );
});

test("literal lone UTF16 reaches native syntax refusal without replacement text", async ({
  page,
}) => {
  await open(page);
  await page
    .getByLabel("Complete request JSON", { exact: true })
    .evaluate((el) => {
      (el as HTMLTextAreaElement).value = String.fromCharCode(0xd800);
      el.dispatchEvent(new Event("input", { bubbles: true }));
    });
  await page
    .getByRole("button", { name: "Evaluate aggregate", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Native refusal envelope", exact: true }),
  ).toBeVisible();
  const raw = await page
    .locator('section[aria-label="Outdoor-air aggregate native example"] pre')
    .innerText();
  expect(JSON.parse(raw).error.code).toBe("strict_json");
  writeFileSync(join(output, "ui-lone-utf16-native.json"), raw);
});

test.afterEach(async ({ page }, info) => {
  const ledger = await page
    .evaluate(() => (window as any).__oaEvents)
    .catch((error) => ({ readError: String(error) }));
  writeFileSync(
    join(
      output,
      "partial-ledger-" + info.testId.replace(/[^a-zA-Z0-9_-]/g, "_") + ".json",
    ),
    JSON.stringify({ status: info.status, ledger }, null, 2) + "\n",
  );
});

test("original case request and independent expected links download exact frozen bytes", async ({
  page,
}) => {
  await open(page);
  await page
    .getByRole("button", { name: "Load 101 original hand cases", exact: true })
    .click();
  await expect(
    page
      .getByRole("combobox", { name: "Original case", exact: true })
      .locator("option"),
  ).toHaveCount(102);
  await page
    .getByText("Original case and expected-response downloads", { exact: true })
    .click();
  for (const [kind, path] of [
    ["case", healthy.casePath],
    ["request", healthy.requestPath],
    ["expected", healthy.expectedPath],
  ]) {
    const pending = page.waitForEvent("download");
    await page
      .locator(
        `a[href="./minimum-oa/cases/${healthy.id.slice(4)}/${kind}.json"]`,
      )
      .click();
    const item = await pending;
    const name = join(output, "original-link-" + kind + ".json");
    await item.saveAs(name);
    assert.deepStrictEqual(
      readFileSync(name),
      readFileSync(join(source, path)),
    );
  }
});
