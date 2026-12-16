import { expect, test, type Page } from "@playwright/test";
import { scheduleCohort } from "./schedule-runtime-fixtures";
declare global {
  interface Window {
    __scheduleGate: {
      read: boolean;
      snapshot: boolean;
      queued: { worker: Worker; data: unknown }[];
      oldRow?: Element;
      requests: string[];
    };
  }
}
const view = (page: Page) =>
  page.locator('[aria-label="Native schedule runtime result"]');
const input = (page: Page) =>
  page.getByLabel("Complete source request, including parameters");
const evaluate = (page: Page) =>
  page
    .getByRole("button", { name: "Evaluate in native WASM", exact: true })
    .click();
async function release(page: Page) {
  await page.evaluate(() => {
    window.__scheduleGate.read = false;
    window.__scheduleGate.snapshot = false;
    for (const row of window.__scheduleGate.queued.splice(0))
      row.worker.dispatchEvent(new MessageEvent("message", { data: row.data }));
  });
}
async function fresh(page: Page, revision: number) {
  const fixture = scheduleCohort("sched-1", 2000, revision);
  await expect(view(page)).toBeVisible();
  await expect(view(page)).toHaveAttribute("aria-hidden", "false");
  const actual = await view(page).evaluate((root) => {
    const fields = [...root.querySelectorAll("thead th")].map((th) =>
      th.textContent!.trim(),
    );
    return [...root.querySelectorAll("tbody tr")].map((row) =>
      Object.fromEntries(
        [...row.querySelectorAll("td")].map((cell, i) => [
          fields[i],
          JSON.parse(cell.textContent!),
        ]),
      ),
    );
  });
  expect(actual).toEqual(
    Array.from({ length: 200 }, (_, i) =>
      Object.fromEntries(
        Object.entries(fixture.expected.trace).map(([key, values]) => [
          key,
          values[i],
        ]),
      ),
    ),
  );
}
test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    window.__scheduleGate = {
      read: false,
      snapshot: false,
      queued: [],
      requests: [],
    };
    const ActualWorker = window.Worker;
    window.Worker = class extends ActualWorker {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        this.addEventListener("message", (event) => {
          const result = event.data?.result;
          if (
            (window.__scheduleGate.snapshot && result?.count !== undefined) ||
            (window.__scheduleGate.read && Array.isArray(result?.timestampUtc))
          ) {
            event.stopImmediatePropagation();
            window.__scheduleGate.queued.push({
              worker: this,
              data: event.data,
            });
          }
        });
      }
      postMessage(...args: Parameters<Worker["postMessage"]>) {
        const request = args[0] as { type?: string; requestJson?: string };
        if (request.type === "evaluate")
          window.__scheduleGate.requests.push(request.requestJson!);
        return super.postMessage(...args);
      }
    };
  });
  await page.goto("./#rules/openfdd.sched-1");
  await input(page).fill(
    JSON.stringify(scheduleCohort("sched-1", 2000).request),
  );
  await evaluate(page);
  await fresh(page, 0);
  await page.evaluate(() => {
    window.__scheduleGate.oldRow = document.querySelector(
      '[aria-label="Native schedule runtime result"] tbody tr',
    )!;
  });
});
test("dirty and held results retain inaccessible presentation then atomically publish all1000freshcells", async ({
  page,
}) => {
  await input(page).fill(
    JSON.stringify(scheduleCohort("sched-1", 2000, 1).request),
  );
  await expect(view(page)).toBeHidden();
  await expect(view(page)).toHaveAttribute("inert", "");
  await expect(view(page)).toHaveAttribute("aria-hidden", "true");
  await expect(view(page).locator("tbody tr")).toHaveCount(200);
  await expect(view(page).locator("button:enabled")).toHaveCount(0);
  expect(
    await page.evaluate(
      () =>
        window.__scheduleGate.oldRow ===
        document.querySelector(
          '[aria-label="Native schedule runtime result"] tbody tr',
        ),
    ),
  ).toBe(true);
  await page.evaluate(() => {
    window.__scheduleGate.read = true;
  });
  await evaluate(page);
  await expect
    .poll(() => page.evaluate(() => window.__scheduleGate.queued.length))
    .toBe(1);
  await expect(view(page)).toBeHidden();
  await input(page).fill(
    JSON.stringify(scheduleCohort("sched-1", 2000, 2).request),
  );
  await evaluate(page);
  await expect
    .poll(() => page.evaluate(() => window.__scheduleGate.queued.length))
    .toBe(2);
  await expect(view(page)).toBeHidden();
  await release(page);
  await fresh(page, 2);
  expect(
    await page.evaluate(
      () =>
        window.__scheduleGate.oldRow ===
        document.querySelector(
          '[aria-label="Native schedule runtime result"] tbody tr',
        ),
    ),
  ).toBe(true);
  expect(await page.evaluate(() => window.__scheduleGate.requests.length)).toBe(
    3,
  );
});
test("refusal removes retained presentation and Clear defeats a held native reply", async ({
  page,
}) => {
  await input(page).fill("{");
  await evaluate(page);
  await expect(view(page)).toHaveCount(0);
  await expect(page.getByRole("status")).not.toBeEmpty();
  await input(page).fill(
    JSON.stringify(scheduleCohort("sched-1", 2000, 3).request),
  );
  await evaluate(page);
  await fresh(page, 3);
  await page.evaluate(() => {
    window.__scheduleGate.snapshot = true;
  });
  await input(page).fill(
    JSON.stringify(scheduleCohort("sched-1", 2000, 4).request),
  );
  await evaluate(page);
  await expect
    .poll(() => page.evaluate(() => window.__scheduleGate.queued.length))
    .toBe(1);
  await page
    .getByRole("button", { name: "Clear local data", exact: true })
    .click();
  await release(page);
  await expect(view(page)).toHaveCount(0);
  await expect(input(page)).toHaveValue("");
  await input(page).fill(
    JSON.stringify(scheduleCohort("sched-1", 2000, 5).request),
  );
  await evaluate(page);
  await fresh(page, 5);
});
