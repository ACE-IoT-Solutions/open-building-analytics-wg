import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { fcuCases } from "./unitary-fcu-fixtures";
declare global {
  interface Window {
    __fcuGate: {
      snapshot: boolean;
      export: boolean;
      queued: { worker: Worker; data: unknown }[];
      terminated: number;
      requests: string[];
    };
  }
}
const fixture = fcuCases.find((row) => row.id.endsWith("fc02-healthy"))!;
const editor = (page: Page) =>
  page.getByLabel("Original FCU request JSON", { exact: true });
const view = (page: Page) =>
  page.getByRole("region", { name: "Complete native FCU result", exact: true });
const evaluate = (page: Page) =>
  page
    .getByRole("button", { name: "Evaluate native FCU", exact: true })
    .click();
function request(revision: number) {
  return fixture.request
    .replaceAll("FCU-A", "FCU-" + revision)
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
    window.__fcuGate.snapshot = false;
    window.__fcuGate.export = false;
    for (const row of window.__fcuGate.queued.splice(0))
      row.worker.dispatchEvent(new MessageEvent("message", { data: row.data }));
  });
}
if (process.env.FCU_FIXTURE_KIND === "positive") {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      window.__fcuGate = {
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
              (window.__fcuGate.snapshot && result?.rowCount !== undefined) ||
              (window.__fcuGate.export &&
                typeof result?.resultJson === "string")
            ) {
              event.stopImmediatePropagation();
              window.__fcuGate.queued.push({ worker: this, data: event.data });
            }
          });
        }
        postMessage(...args: Parameters<Worker["postMessage"]>) {
          const message = args[0] as { type?: string; requestJson?: string };
          if (message.type === "evaluate")
            window.__fcuGate.requests.push(message.requestJson!);
          return super.postMessage(...args);
        }
        terminate() {
          window.__fcuGate.terminated++;
          return super.terminate();
        }
      };
    });
    await page.goto("./#rules/" + fixture.ruleId);
    await editor(page).fill(fixture.request);
    await evaluate(page);
    await expect(view(page)).toBeVisible();
  });
  test("held native multi-edit publishes only current request and Clear defeats late replies", async ({
    page,
  }) => {
    await page.evaluate(() => {
      window.__fcuGate.snapshot = true;
    });
    await editor(page).fill(request(1));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__fcuGate.queued.length))
      .toBe(1);
    await editor(page).fill(request(2));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__fcuGate.queued.length))
      .toBe(2);
    await expect(view(page)).toHaveCount(0);
    await expect(
      page.getByRole("button", {
        name: "Download original request and exact native response",
        exact: true,
      }),
    ).toBeDisabled();
    await release(page);
    await expect(view(page)).toContainText("FCU-2");
    await expect(view(page)).not.toContainText("FCU-1");
    await expect(view(page).locator("tbody tr").first()).toContainText(
      "1970-01-01T00:02:00",
    );
    await page.evaluate(() => {
      window.__fcuGate.snapshot = true;
    });
    await editor(page).fill(request(3));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__fcuGate.queued.length))
      .toBe(1);
    await page
      .getByRole("button", { name: "Clear FCU session", exact: true })
      .click();
    await release(page);
    await expect(editor(page)).toHaveValue("");
    await expect(view(page)).toHaveCount(0);
    await editor(page).fill(request(4));
    await evaluate(page);
    await expect(view(page)).toContainText("FCU-4");
  });
  test("held exports cannot outlive edits and native refusals remove every active view", async ({
    page,
  }) => {
    const downloads: string[] = [];
    page.on("download", (d) => downloads.push(d.suggestedFilename()));
    await page.evaluate(() => {
      window.__fcuGate.export = true;
    });
    await page
      .getByRole("button", {
        name: "Download original request and exact native response",
        exact: true,
      })
      .click();
    await expect
      .poll(() => page.evaluate(() => window.__fcuGate.queued.length))
      .toBe(1);
    await editor(page).fill(request(1));
    await release(page);
    await evaluate(page);
    await expect(view(page)).toContainText("FCU-1");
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
      .getByRole("button", { name: "Clear FCU session", exact: true })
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
      window.__fcuGate.snapshot = true;
    });
    await editor(page).fill(request(1));
    await evaluate(page);
    await expect
      .poll(() => page.evaluate(() => window.__fcuGate.queued.length))
      .toBe(1);
    await page.goto("./#rules/g36.fcu.fc03");
    await expect(editor(page)).toHaveValue("");
    await release(page);
    await expect(view(page)).toHaveCount(0);
    expect(
      await page.evaluate(() => window.__fcuGate.terminated),
    ).toBeGreaterThan(0);
  });
  test("invalidUTF8 refuses before evaluation while valid multibyte source and exponent remain exact", async ({
    page,
  }) => {
    const before = await page.evaluate(() => window.__fcuGate.requests.length);
    await page
      .getByLabel("Local FCU JSON file", { exact: true })
      .setInputFiles({
        name: "invalid.json",
        mimeType: "application/json",
        buffer: Buffer.from([0x7b, 0x22, 0xc3, 0x28, 0x22, 0x7d]),
      });
    await expect(page.getByRole("alert")).toContainText("Invalid UTF-8");
    await expect(editor(page)).toHaveValue("");
    await expect(view(page)).toHaveCount(0);
    expect(await page.evaluate(() => window.__fcuGate.requests.length)).toBe(
      before,
    );
    const text = fixture.request
      .replaceAll("FCU-A", "FCU-源-🌡️-é")
      .replace('"eS":1', '"eS":1e0');
    await page
      .getByLabel("Local FCU JSON file", { exact: true })
      .setInputFiles({
        name: "unicode.json",
        mimeType: "application/json",
        buffer: Buffer.from(text, "utf8"),
      });
    await expect(editor(page)).toHaveValue(text);
    await evaluate(page);
    await expect(view(page)).toContainText("FCU-源-🌡️-é");
    expect(await page.evaluate(() => window.__fcuGate.requests.at(-1))).toBe(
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
          equipmentId: "FCU-源-🌡️-é",
        });
    }
  });
}
