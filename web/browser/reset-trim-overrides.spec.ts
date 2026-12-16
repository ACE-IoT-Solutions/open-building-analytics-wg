import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resetTrimCases } from "./reset-trim-fixtures";
import {
  observeResetTrimWorker,
  resetTrimTransport,
} from "./reset-trim-preview-client";

declare global {
  interface Window {
    __overrideProbe: {
      hold: boolean;
      holdExport: boolean;
      queued: { worker: Worker; data: unknown }[];
      requests: string[];
      fileHold: boolean;
      files: ((failure?: string) => void)[];
    };
  }
}
const fixture = resetTrimCases.find((c) => c.caseId === "R-fault")!;
const sourceEditor = (page: Page) =>
  page.getByLabel("Original raw JSON request", { exact: true });
const result = (page: Page) =>
  page.getByRole("region", {
    name: "Exact native RESET/TRIM result",
    exact: true,
  });
async function downloaded(page: Page, name: string) {
  const pending = page.waitForEvent("download");
  await page.getByRole("button", { name, exact: true }).click();
  return readFileSync((await (await pending).path())!, "utf8");
}
async function load(page: Page) {
  await page.goto("./#rules/openfdd.reset-1");
  await sourceEditor(page).fill(fixture.requestJson);
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
}
test.beforeEach(async ({ page }) => {
  observeResetTrimWorker(page);
  await page.addInitScript(() => {
    window.__overrideProbe = {
      hold: false,
      holdExport: false,
      queued: [],
      requests: [],
      fileHold: false,
      files: [],
    };
    const actualText = File.prototype.text;
    File.prototype.text = async function () {
      const text = await actualText.call(this);
      if (window.__overrideProbe.fileHold)
        await new Promise<void>((resolve, reject) =>
          window.__overrideProbe.files.push((failure) =>
            failure ? reject(new Error(failure)) : resolve(),
          ),
        );
      return text;
    };
    const ActualWorker = window.Worker;
    window.Worker = class extends ActualWorker {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        this.addEventListener("message", (event) => {
          if (
            (window.__overrideProbe.hold &&
              event.data?.result?.timelineCount !== undefined) ||
            (window.__overrideProbe.holdExport &&
              typeof event.data?.result?.resultJson === "string")
          ) {
            event.stopImmediatePropagation();
            window.__overrideProbe.queued.push({
              worker: this,
              data: event.data,
            });
          }
        });
      }
      postMessage(...args: Parameters<Worker["postMessage"]>) {
        const message = args[0] as { type?: string; requestJson?: string };
        if (message.type === "evaluate")
          window.__overrideProbe.requests.push(message.requestJson!);
        return super.postMessage(...args);
      }
    };
  });
});

test("a native response export resolving after a control edit cannot download stale results", async ({
  page,
}) => {
  await load(page);
  const downloads: string[] = [];
  page.on("download", (download) =>
    downloads.push(download.suggestedFilename()),
  );
  await page.evaluate(() => (window.__overrideProbe.holdExport = true));
  await page
    .getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    })
    .click();
  await page.waitForFunction(() => window.__overrideProbe.queued.length === 1);
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page.evaluate(async () => {
    window.__overrideProbe.holdExport = false;
    for (const { worker, data } of window.__overrideProbe.queued.splice(0))
      worker.dispatchEvent(new MessageEvent("message", { data }));
    await Promise.resolve();
    await Promise.resolve();
  });
  expect(downloads).toEqual([]);
  expect(await sourceEditor(page).inputValue()).toBe(fixture.requestJson);
  const fresh = JSON.parse(
    await downloaded(page, "Download exact native response JSON"),
  );
  expect(
    fresh.timeline.map((row: { confirmed: number }) => row.confirmed),
  ).not.toEqual(
    (fixture.expected as { timeline: { confirmed: number }[] }).timeline.map(
      (row) => row.confirmed,
    ),
  );
});

test("rejected stale file reads cannot reveal a discarded error after manual edits", async ({
  page,
}) => {
  await load(page);
  await page.evaluate(() => (window.__overrideProbe.fileHold = true));
  await page
    .getByLabel("Caller-owned JSON request file", { exact: true })
    .setInputFiles({
      name: "rejected.json",
      mimeType: "application/json",
      buffer: Buffer.from(fixture.requestJson),
    });
  await page.waitForFunction(() => window.__overrideProbe.files.length === 1);
  await sourceEditor(page).fill("{}");
  await page.evaluate(() => {
    window.__overrideProbe.fileHold = false;
    for (const reject of window.__overrideProbe.files.splice(0))
      reject("discarded private error");
  });
  await expect(page.getByRole("alert")).toHaveCount(0);
  expect(await sourceEditor(page).inputValue()).toBe("{}");
  await expect(result(page)).toBeHidden();
});

test("original source stays exact while literal overrides and effective downloads match native submission", async ({
  page,
}) => {
  await load(page);
  await page.locator("#reset-trim-confirm_min").fill("60.00");
  await page.locator("#reset-trim-poll").fill("150.0");
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  expect(await sourceEditor(page).inputValue()).toBe(fixture.requestJson);
  const list = page.getByLabel("Applied control overrides", { exact: true });
  await expect(list).toContainText("60.00");
  await expect(list).toContainText("150.0");
  const effective = await downloaded(page, "Download effective request JSON");
  expect(effective).toBe(
    await page.evaluate(() => window.__overrideProbe.requests.at(-1)),
  );
  const expected = await resetTrimTransport(
    page,
    async (Engine, text) => {
      const engine = new Engine();
      const snapshot = await engine.evaluate("openfdd.reset-1", text);
      const output = (await engine.export(snapshot.token)).resultJson;
      engine.close();
      return output;
    },
    effective,
  );
  expect(await downloaded(page, "Download exact native response JSON")).toBe(
    expected,
  );
  await page
    .getByRole("button", {
      name: "Apply effective request to editor",
      exact: true,
    })
    .click();
  expect(await sourceEditor(page).inputValue()).toBe(effective);
  await expect(list).toHaveCount(0);
  await expect(result(page)).toBeHidden();
  await expect(
    page.getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    }),
  ).toBeDisabled();
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  expect(await downloaded(page, "Download exact native response JSON")).toBe(
    expected,
  );
});

test("queued edits coalesce and raw edit cancels the queued evaluation and override state", async ({
  page,
}) => {
  await load(page);
  await page.evaluate(() => {
    window.__overrideProbe.requests = [];
    for (const [id, value] of [
      ["confirm_min", "0"],
      ["confirm_min", "60"],
      ["poll", "150"],
    ]) {
      const input = document.querySelector<HTMLInputElement>(
        `#reset-trim-${id}`,
      )!;
      input.value = value;
      input.dispatchEvent(new Event("input", { bubbles: true }));
    }
  });
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  const requests = await page.evaluate(() => window.__overrideProbe.requests);
  expect(requests).toHaveLength(1);
  expect(JSON.parse(requests[0]).parameters.confirm_min).toBe(60);
  expect(JSON.parse(requests[0]).poll_seconds).toBe(150);
  await page.evaluate(() => {
    window.__overrideProbe.requests = [];
    const input = document.querySelector<HTMLInputElement>(
      "#reset-trim-confirm_min",
    )!;
    input.value = "30";
    input.dispatchEvent(new Event("input", { bubbles: true }));
    const editor = document.querySelector<HTMLTextAreaElement>("textarea")!;
    editor.value = "{}";
    editor.dispatchEvent(new Event("input", { bubbles: true }));
  });
  await expect(result(page)).toBeHidden();
  expect(await page.evaluate(() => window.__overrideProbe.requests)).toEqual(
    [],
  );
  await expect(
    page.getByLabel("Applied control overrides", { exact: true }),
  ).toHaveCount(0);
});

test("late real-worker reply cannot restore snapshots after raw edits or Clear", async ({
  page,
}) => {
  for (const action of ["raw", "clear", "file", "selection"]) {
    await load(page);
    await page.evaluate(() => (window.__overrideProbe.hold = true));
    await page.locator("#reset-trim-confirm_min").fill("60");
    await page.waitForFunction(
      () => window.__overrideProbe.queued.length === 1,
    );
    await expect(
      page.getByRole("button", {
        name: "Download exact native response JSON",
        exact: true,
      }),
    ).toBeDisabled();
    if (action === "raw") await sourceEditor(page).fill("{}");
    else if (action === "clear")
      await page
        .getByRole("button", { name: "Clear RESET/TRIM session", exact: true })
        .click();
    else if (action === "file")
      await page
        .getByLabel("Caller-owned JSON request file", { exact: true })
        .setInputFiles({
          name: "raced.json",
          mimeType: "application/json",
          buffer: Buffer.from(fixture.requestJson),
        });
    else
      await page
        .getByRole("combobox", { name: /Literal composite example/ })
        .selectOption("R-fault");
    await page.evaluate(() => {
      window.__overrideProbe.hold = false;
      for (const { worker, data } of window.__overrideProbe.queued.splice(0))
        worker.dispatchEvent(new MessageEvent("message", { data }));
    });
    await expect(result(page)).toBeHidden();
    await expect(
      page.getByLabel("Applied control overrides", { exact: true }),
    ).toHaveCount(0);
    expect(await sourceEditor(page).inputValue()).toBe(
      action === "raw" ? "{}" : action === "clear" ? "" : fixture.requestJson,
    );
    await sourceEditor(page).fill(fixture.requestJson);
    await page
      .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
      .click();
    await expect(result(page)).toHaveAttribute("data-view-index", "0");
    expect(
      JSON.parse(await downloaded(page, "Download exact native response JSON")),
    ).toEqual(fixture.expected);
  }
});

test("example load supersedes an active override evaluation with a fresh original fold", async ({
  page,
}) => {
  await load(page);
  await page.evaluate(() => (window.__overrideProbe.hold = true));
  await page.locator("#reset-trim-confirm_min").fill("60");
  await page.waitForFunction(() => window.__overrideProbe.queued.length === 1);
  await page
    .getByRole("combobox", { name: /Literal composite example/ })
    .selectOption("R-fault");
  await page
    .getByRole("button", {
      name: "Load literal request and evaluate natively",
      exact: true,
    })
    .click();
  await page.evaluate(() => {
    window.__overrideProbe.hold = false;
    for (const { worker, data } of window.__overrideProbe.queued.splice(0))
      worker.dispatchEvent(new MessageEvent("message", { data }));
  });
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  expect(await sourceEditor(page).inputValue()).toBe(fixture.requestJson);
  await expect(
    page.getByLabel("Applied control overrides", { exact: true }),
  ).toHaveCount(0);
  expect(
    JSON.parse(await downloaded(page, "Download exact native response JSON")),
  ).toEqual(fixture.expected);
});

test("failed controls retain prior valid overrides; reset, file and example actions clear them", async ({
  page,
}) => {
  await load(page);
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page.locator("#reset-trim-confirm_min").fill("");
  await expect(page.getByRole("alert")).toContainText("finite ASCII number");
  expect(await sourceEditor(page).inputValue()).toBe(fixture.requestJson);
  await expect(
    page.getByLabel("Applied control overrides", { exact: true }),
  ).toContainText("60");
  await expect(result(page)).toBeHidden();
  const effective = await downloaded(page, "Download effective request JSON");
  expect(JSON.parse(effective).parameters.confirm_min).toBe(60);
  await page
    .getByRole("button", {
      name: "Clear control overrides and evaluate original source",
      exact: true,
    })
    .click();
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  expect(
    JSON.parse(await downloaded(page, "Download exact native response JSON")),
  ).toEqual(fixture.expected);
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page
    .getByLabel("Caller-owned JSON request file", { exact: true })
    .setInputFiles({
      name: "input.json",
      mimeType: "application/json",
      buffer: Buffer.from(fixture.requestJson),
    });
  await expect(
    page.getByLabel("Applied control overrides", { exact: true }),
  ).toHaveCount(0);
  await expect(result(page)).toBeHidden();
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page
    .getByRole("combobox", { name: /Literal composite example/ })
    .selectOption("R-fault");
  await expect(
    page.getByLabel("Applied control overrides", { exact: true }),
  ).toHaveCount(0);
  await page
    .getByRole("button", {
      name: "Load literal request and evaluate natively",
      exact: true,
    })
    .click();
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
});

test("late file reads and native errors never restore discarded source overrides or exports", async ({
  page,
}) => {
  await load(page);
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page.evaluate(() => (window.__overrideProbe.fileHold = true));
  await page
    .getByLabel("Caller-owned JSON request file", { exact: true })
    .setInputFiles({
      name: "held.json",
      mimeType: "application/json",
      buffer: Buffer.from(fixture.requestJson),
    });
  await page.waitForFunction(() => window.__overrideProbe.files.length === 1);
  await sourceEditor(page).fill("{}");
  await page.evaluate(() => {
    window.__overrideProbe.fileHold = false;
    for (const release of window.__overrideProbe.files.splice(0)) release();
  });
  expect(await sourceEditor(page).inputValue()).toBe("{}");
  await expect(
    page.getByLabel("Applied control overrides", { exact: true }),
  ).toHaveCount(0);
  await expect(result(page)).toBeHidden();
  await sourceEditor(page).fill(fixture.requestJson);
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  await expect(result(page)).toHaveAttribute("data-view-index", "0");
  await page.locator("#reset-trim-poll").fill("0");
  await expect(
    page.getByLabel("Exact native error JSON", { exact: true }),
  ).toBeVisible();
  await expect(result(page)).toBeHidden();
  expect(await sourceEditor(page).inputValue()).toBe(fixture.requestJson);
  const effective = await downloaded(page, "Download effective request JSON");
  expect(JSON.parse(effective).poll_seconds).toBe(0);
  expect(effective).toBe(
    await page.evaluate(() => window.__overrideProbe.requests.at(-1)),
  );
  await sourceEditor(page).fill("{}");
  await expect(
    page.getByLabel("Exact native error JSON", { exact: true }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    }),
  ).toBeDisabled();
});
