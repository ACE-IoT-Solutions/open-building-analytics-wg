import { expect, test } from "@playwright/test";
import { resetTrimCohort } from "./reset-trim-fixtures";

// Presentation-only mutation after the actual native worker has replied. Native
// conformance and byte-exact export tests run separately without this adapter.
test("adjacent row memo entries update every exact displayed field independently", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const ActualWorker = window.Worker;
    const probe = { phase: 0, evaluations: 0 };
    Object.assign(window, { rowPresentationProbe: probe });
    window.Worker = class extends ActualWorker {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        let forwarding = false;
        this.addEventListener("message", (event) => {
          if (forwarding || !event.data?.result?.timeline) return;
          event.stopImmediatePropagation();
          probe.evaluations++;
          const result = event.data.result;
          const phase = probe.phase;
          result.timeline.rows = [0, 1].map((index) => ({
            equipment_id: `${phase ? "新" : "old"} equipment ${index}`,
            timestamp_utc: phase
              ? `9999-12-31T23:59:5${index}.123456Z`
              : `0001-01-01T00:00:0${index}Z`,
            held_seconds: phase ? (index ? null : -0) : 300 + index,
            gap_after: phase ? index : 1 - index,
            proof_active: phase ? 1 - index : index,
            raw_fault: phase ? index : 1 - index,
            streak_elapsed: phase ? 900 + index : null,
            confirmed: phase ? 1 - index : index,
          }));
          result.summary.rows = [0, 1].map((index) => ({
            equipment_id: `${phase ? "新" : "old"} summary ${index}`,
            fault_hours: phase ? `12345678901234567890.${index}000` : null,
            covered_hours: phase ? null : `0.${index}000`,
            active_hours: phase ? `2.${index}000000` : `1.${index}000000`,
            fault_pct: phase ? `99.${index}000` : `0.${index}000`,
          }));
          result.summaryCount = 2;
          forwarding = true;
          this.dispatchEvent(new MessageEvent("message", { data: event.data }));
          forwarding = false;
        });
      }
    };
  });
  await page.goto("./#rules/openfdd.reset-1");
  const request = resetTrimCohort("openfdd.reset-1", 2000).request;
  await page
    .getByLabel("Original raw JSON request", { exact: true })
    .fill(JSON.stringify(request));
  await page
    .getByRole("button", {
      name: "Evaluate native RESET/TRIM",
      exact: true,
    })
    .click();
  const region = page.locator('[aria-label="Exact native RESET/TRIM result"]');
  const cells = () =>
    region
      .locator("tbody")
      .evaluateAll((bodies) =>
        bodies.map((body) =>
          Array.from(body.querySelectorAll("tr"), (row) =>
            Array.from(row.querySelectorAll("td"), (cell) => cell.textContent),
          ),
        ),
      );
  await expect(region).toHaveAttribute("data-view-index", "0");
  expect(await cells()).toEqual([
    [
      [
        "0",
        "old equipment 0",
        "0001-01-01T00:00:00Z",
        "300",
        "1",
        "0",
        "1",
        "NULL",
        "0",
      ],
      [
        "1",
        "old equipment 1",
        "0001-01-01T00:00:01Z",
        "301",
        "0",
        "1",
        "0",
        "NULL",
        "1",
      ],
    ],
    [
      ["old summary 0", "NULL", "0.0000", "1.0000000", "0.0000"],
      ["old summary 1", "NULL", "0.1000", "1.1000000", "0.1000"],
    ],
  ]);
  const oldToken = await region.getAttribute("data-token");
  await page.evaluate(() => {
    (
      window as unknown as { rowPresentationProbe: { phase: number } }
    ).rowPresentationProbe.phase = 1;
  });
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect.poll(() => region.getAttribute("data-token")).not.toBe(oldToken);
  await expect(region).toHaveAttribute("data-view-index", "0");
  expect(await cells()).toEqual([
    [
      [
        "0",
        "新 equipment 0",
        "9999-12-31T23:59:50.123456Z",
        "-0.0",
        "0",
        "1",
        "0",
        "900",
        "1",
      ],
      [
        "1",
        "新 equipment 1",
        "9999-12-31T23:59:51.123456Z",
        "NULL",
        "1",
        "0",
        "1",
        "901",
        "0",
      ],
    ],
    [
      [
        "新 summary 0",
        "12345678901234567890.0000",
        "NULL",
        "2.0000000",
        "99.0000",
      ],
      [
        "新 summary 1",
        "12345678901234567890.1000",
        "NULL",
        "2.1000000",
        "99.1000",
      ],
    ],
  ]);
  await expect(region.locator("[data-native-row]")).toHaveCount(2);
  await expect(region.locator("[data-summary-row] code")).toHaveCount(10);
  expect(await region.locator("[data-native-row] code").count()).toBe(0);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(50);
  expect(
    await page.evaluate(
      () =>
        (window as unknown as { rowPresentationProbe: { evaluations: number } })
          .rowPresentationProbe.evaluations,
    ),
  ).toBe(2);
});
