import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resetTrimCohort } from "./reset-trim-fixtures";
const timelineKeys = [
  "equipment_id",
  "timestamp_utc",
  "held_seconds",
  "gap_after",
  "proof_active",
  "raw_fault",
  "streak_elapsed",
  "confirmed",
];
const summaryKeys = [
  "equipment_id",
  "fault_hours",
  "covered_hours",
  "active_hours",
  "fault_pct",
];
const region = '[aria-label="Exact native RESET/TRIM result"]';
const display = (value: unknown) =>
  value === null ? "NULL" : Object.is(value, -0) ? "-0.0" : String(value);
async function exported(page: Page) {
  const pending = page.waitForEvent("download");
  await page
    .getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    })
    .click();
  return readFileSync((await (await pending).path())!, "utf8");
}
async function check(
  page: Page,
  output: Record<string, unknown>[],
  start: number,
) {
  await expect(page.locator(region)).toHaveAttribute(
    "data-view-index",
    String(start),
  );
  const expected = output
    .slice(start, start + 200)
    .map((row, offset) => [
      String(start + offset),
      ...timelineKeys.map((key) => display(row[key])),
    ]);
  await expect
    .poll(() =>
      page
        .locator(`${region} tbody`)
        .first()
        .evaluate((body) =>
          [...body.querySelectorAll("tr")].map((row) =>
            [...row.querySelectorAll("td")].map((cell) => cell.textContent),
          ),
        ),
    )
    .toEqual(expected);
  expect(
    await page
      .locator(`${region} [data-native-row]`)
      .evaluateAll((rows) =>
        rows.map((row) => row.getAttribute("data-native-row")),
      ),
  ).toEqual(expected.map((_, offset) => String(start + offset)));
}
test("body cache owners follow adopted pages through overlap, last, empty, pending and shrink", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const Native = window.Worker;
    const probe = { hold: false, ready: false, release: () => {} };
    Object.assign(window, { bodyProbe: probe });
    window.Worker = class extends Native {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        this.addEventListener("message", (event) => {
          if (!probe.hold || !event.data?.result?.timeline) return;
          event.stopImmediatePropagation();
          probe.ready = true;
          probe.release = () => {
            probe.hold = false;
            probe.ready = false;
            this.dispatchEvent(
              new MessageEvent("message", { data: event.data }),
            );
          };
        });
      }
    };
  });
  await page.goto("./#rules/openfdd.reset-1");
  const { request } = resetTrimCohort("openfdd.reset-1", 2000);
  const evaluate = async (input: unknown) => {
    await page
      .getByLabel("Original raw JSON request", { exact: true })
      .fill(JSON.stringify(input));
    await page
      .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
      .click();
    await expect(page.locator(region)).toHaveAttribute("data-view-index", "0");
    return JSON.parse(await exported(page));
  };
  let output = await evaluate(request);
  await check(page, output.timeline, 0);
  const index = page.getByLabel("Original response row index", { exact: true });
  const summaryIndex = page.getByLabel("Summary row index", { exact: true });
  for (const start of [199, 198, 1999, 2000, 2500, 0]) {
    await index.fill(String(start));
    await check(page, output.timeline, start);
  }
  await summaryIndex.fill("1");
  await expect(
    page.locator(`${region} tbody`).nth(1).locator("tr"),
  ).toHaveCount(0);
  await summaryIndex.fill("0");
  await expect
    .poll(() =>
      page
        .locator(`${region} tbody`)
        .nth(1)
        .evaluate((body) =>
          [...body.querySelectorAll("tr")].map((row) =>
            [...row.querySelectorAll("td")].map((cell) => cell.textContent),
          ),
        ),
    )
    .toEqual(
      output.source_summary.map((row: Record<string, unknown>) =>
        summaryKeys.map((key) => display(row[key])),
      ),
    );
  for (const start of [1999, 2500]) {
    await index.fill(String(start));
    await check(page, output.timeline, start);
    const previousText = await page
      .locator(`${region} tbody`)
      .allTextContents();
    await page.evaluate(() => {
      (window as unknown as { bodyProbe: { hold: boolean } }).bodyProbe.hold =
        true;
    });
    await page
      .locator("#reset-trim-confirm_min")
      .fill(start === 1999 ? "60" : "0");
    await expect(page.locator(region)).toBeHidden();
    await expect(page.locator(region)).toHaveAttribute("inert", "");
    await expect(page.locator(region)).toHaveAttribute("aria-hidden", "true");
    await expect(
      page.locator(`${region} [data-native-row], ${region} [data-summary-row]`),
    ).toHaveCount(0);
    expect(await page.locator(region).getAttribute("data-token")).toBeNull();
    expect(
      await page.locator(region).getAttribute("data-view-index"),
    ).toBeNull();
    expect(await page.locator(`${region} tbody`).allTextContents()).toEqual(
      previousText,
    );
    await page.waitForFunction(
      () =>
        (window as unknown as { bodyProbe: { ready: boolean } }).bodyProbe
          .ready,
    );
    await page.evaluate(() =>
      (
        window as unknown as { bodyProbe: { release: () => void } }
      ).bodyProbe.release(),
    );
    await expect(page.locator(region)).toHaveAttribute("data-view-index", "0");
    output = JSON.parse(await exported(page));
    await check(page, output.timeline, 0);
  }
  for (const count of [2, 2000, 0, 2000]) {
    output = await evaluate({
      ...request,
      history: request.history.slice(0, count),
    });
    await check(page, output.timeline, 0);
  }
  await page
    .getByRole("button", { name: "Clear RESET/TRIM session", exact: true })
    .click();
  expect(
    (await page.locator(`${region} tbody`).allTextContents()).join("").trim(),
  ).toBe("");
  await expect(
    page.locator(`${region} [data-native-row], ${region} [data-summary-row]`),
  ).toHaveCount(0);
  output = await evaluate(request);
  await check(page, output.timeline, 0);
  await page.goto("./#rules");
  await expect(page.locator(region)).toHaveCount(0);
  await page.goto("./#rules/openfdd.reset-1");
  output = await evaluate(request);
  await check(page, output.timeline, 0);
});
