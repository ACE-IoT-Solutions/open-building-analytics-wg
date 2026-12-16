import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { szvavCases } from "./unitary-szvav-native-fixtures";
declare global {
  interface Window {
    __szvavGate: {
      snapshot: boolean;
      export: boolean;
      queued: { worker: Worker; data: unknown }[];
      terminated: number;
      requests: string[];
    };
  }
}
const fixture = szvavCases.find((row) => row.id.endsWith("fc02-healthy"))!;
const editor = (page: Page) =>
  page.getByLabel("Original SZVAV request JSON", { exact: true });
const view = (page: Page) =>
  page.getByRole("region", {
    name: "Complete native SZVAV result",
    exact: true,
  });
const evaluate = (page: Page) =>
  page
    .getByRole("button", { name: "Evaluate native SZVAV", exact: true })
    .click();
function request(revision: number) {
  return fixture.request
    .replaceAll("hand-sz", "SZVAV-" + revision)
    .replace(/"(1970-01-01T[^"]+Z)"/g, (_, timestamp: string) =>
      JSON.stringify(
        new Date(Date.parse(timestamp) + revision * 60000)
          .toISOString()
          .replace("Z", "000Z"),
      ),
    );
}
async function release(page: Page) {
  await page.evaluate(() => {
    window.__szvavGate.snapshot = false;
    window.__szvavGate.export = false;
    for (const row of window.__szvavGate.queued.splice(0))
      row.worker.dispatchEvent(new MessageEvent("message", { data: row.data }));
  });
}
if (process.env.SZVAV_FIXTURE_KIND === "positive") {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      window.__szvavGate = {
        snapshot: false,
        export: false,
        queued: [],
        terminated: 0,
        requests: [],
      };
      const ActualWorker = window.Worker;
      window.Worker = class extends ActualWorker {
        constructor(url: string | URL, options?: WorkerOptions) {
          super(url, options);
          this.addEventListener("message", (event) => {
            const result = event.data?.result;
            if (
              (window.__szvavGate.snapshot && result?.rowCount !== undefined) ||
              (window.__szvavGate.export &&
                typeof result?.resultJson === "string")
            ) {
              event.stopImmediatePropagation();
              window.__szvavGate.queued.push({
                worker: this,
                data: event.data,
              });
            }
          });
        }
        postMessage(...args: Parameters<Worker["postMessage"]>) {
          const message = args[0] as { type?: string; requestJson?: string };
          if (message.type === "evaluate")
            window.__szvavGate.requests.push(message.requestJson!);
          return super.postMessage(...args);
        }
        terminate() {
          window.__szvavGate.terminated++;
          return super.terminate();
        }
      };
    });
    await page.goto("./#rules/" + fixture.ruleId);
    await page
      .getByRole("radio", { name: "Derived raw profile v1", exact: true })
      .check();
    await editor(page).fill(fixture.request);
    await evaluate(page);
    await expect(view(page)).toBeVisible();
  });
  test("held native multi-edit publishes only current request and Clear defeats late replies", async ({
    page,
  }) => {
    await page.evaluate(() => {
      window.__szvavGate.snapshot = true;
    });
    await editor(page).fill(request(1));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__szvavGate.queued.length))
      .toBe(1);
    await editor(page).fill(request(2));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__szvavGate.queued.length))
      .toBe(2);
    await expect(view(page)).toHaveCount(0);
    await expect(
      page.getByRole("button", {
        name: "Download original request and exact native response",
        exact: true,
      }),
    ).toBeDisabled();
    await release(page);
    await expect(view(page)).toContainText("SZVAV-2");
    await expect(view(page)).not.toContainText("SZVAV-1");
    await expect(view(page).locator("tbody tr").first()).toContainText(
      "1970-01-01T00:02:00",
    );
    await page.evaluate(() => {
      window.__szvavGate.snapshot = true;
    });
    await editor(page).fill(request(3));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__szvavGate.queued.length))
      .toBe(1);
    await page
      .getByRole("button", { name: "Clear SZVAV session", exact: true })
      .click();
    await release(page);
    await expect(editor(page)).toHaveValue("");
    await expect(view(page)).toHaveCount(0);
    await editor(page).fill(request(4));
    await evaluate(page);
    await expect(view(page)).toContainText("SZVAV-4");
  });
  test("held exports cannot outlive edits and native refusals remove every active view", async ({
    page,
  }) => {
    const downloads: string[] = [];
    page.on("download", (d) => downloads.push(d.suggestedFilename()));
    await page.evaluate(() => {
      window.__szvavGate.export = true;
    });
    await page
      .getByRole("button", {
        name: "Download original request and exact native response",
        exact: true,
      })
      .click();
    await expect
      .poll(() => page.evaluate(() => window.__szvavGate.queued.length))
      .toBe(1);
    await editor(page).fill(request(1));
    await release(page);
    await evaluate(page);
    await expect(view(page)).toContainText("SZVAV-1");
    expect(downloads).toEqual([]);
    await editor(page).fill("{");
    await evaluate(page);
    await expect(page.getByRole("alert")).toBeVisible();
    await expect(view(page)).toHaveCount(0);
    await expect(
      page.getByRole("button", {
        name: "Download exact native refusal",
        exact: true,
      }),
    ).toBeVisible();
    await page
      .getByRole("button", { name: "Clear SZVAV session", exact: true })
      .click();
    await expect(page.getByRole("alert")).toHaveCount(0);
    await expect(
      page.getByRole("button", {
        name: "Download exact native refusal",
        exact: true,
      }),
    ).toHaveCount(0);
  });
  test("hash route change terminates the old worker and never carries bindings or results", async ({
    page,
  }) => {
    await page.evaluate(() => {
      window.__szvavGate.snapshot = true;
    });
    await editor(page).fill(request(1));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__szvavGate.queued.length))
      .toBe(1);
    await page.goto("./#rules/g36.szvav.fc03");
    await page
      .getByRole("radio", { name: "Derived raw profile v1", exact: true })
      .check();
    await expect(editor(page)).toHaveValue("");
    await release(page);
    await expect(view(page)).toHaveCount(0);
    expect(
      await page.evaluate(() => window.__szvavGate.terminated),
    ).toBeGreaterThan(0);
  });
  test("invalidUTF8 refuses before evaluation while valid multibyte source and exponent remain exact", async ({
    page,
  }) => {
    const before = await page.evaluate(
      () => window.__szvavGate.requests.length,
    );
    await page
      .getByLabel("Local SZVAV JSON file", { exact: true })
      .setInputFiles({
        name: "invalid.json",
        mimeType: "application/json",
        buffer: Buffer.from([0x7b, 0x22, 0xc3, 0x28, 0x22, 0x7d]),
      });
    await expect(page.getByRole("alert")).toContainText("Invalid UTF-8");
    await expect(editor(page)).toHaveValue("");
    await expect(view(page)).toHaveCount(0);
    expect(await page.evaluate(() => window.__szvavGate.requests.length)).toBe(
      before,
    );
    const text = fixture.request
      .replaceAll("hand-sz", "SZVAV-源-🌡️-é")
      .replace('"modeDelaySeconds": 0', '"modeDelaySeconds": 0e0');
    expect(text).toContain("0e0");
    await page
      .getByLabel("Local SZVAV JSON file", { exact: true })
      .setInputFiles({
        name: "unicode.json",
        mimeType: "application/json",
        buffer: Buffer.from(text, "utf8"),
      });
    await expect(editor(page)).toHaveValue(text);
    await evaluate(page);
    await expect(view(page)).toContainText("SZVAV-源-🌡️-é");
    expect(await page.evaluate(() => window.__szvavGate.requests.at(-1))).toBe(
      text,
    );
    const downloads: import("@playwright/test").Download[] = [];
    page.on("download", (d) => downloads.push(d));
    await page
      .getByRole("button", {
        name: "Download original request and exact native response",
        exact: true,
      })
      .click();
    await expect.poll(() => downloads.length).toBe(2);
    for (const download of downloads) {
      const actual = readFileSync((await download.path())!, "utf8");
      if (download.suggestedFilename().includes("original-request"))
        expect(actual).toBe(text);
      else
        expect(JSON.parse(actual)).toEqual({
          ...fixture.expected,
          equipmentId: "SZVAV-源-🌡️-é",
        });
    }
  });
}
