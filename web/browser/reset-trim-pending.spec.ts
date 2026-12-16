import { expect, test } from "@playwright/test";
import { resetTrimCases } from "./reset-trim-fixtures";
import { observeResetTrimWorker } from "./reset-trim-preview-client";
import {
  assertPendingConcealment,
  readyFindWitness,
} from "./reset-trim-pending-proof";

test("pending cells are inaccessible, lose identities and clear after refusal and Clear", async ({
  page,
}, info) => {
  observeResetTrimWorker(page);
  await page.addInitScript(() => {
    const ActualWorker = window.Worker;
    const probe = { hold: false, ready: false, release: () => {} };
    (window as unknown as { pendingProbe: typeof probe }).pendingProbe = probe;
    window.Worker = class extends ActualWorker {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        this.addEventListener("message", (event) => {
          if (!probe.hold || event.data?.result?.timelineCount === undefined)
            return;
          event.stopImmediatePropagation();
          probe.ready = true;
          probe.release = () => {
            probe.hold = false;
            this.dispatchEvent(
              new MessageEvent("message", {
                data: { id: event.data.id, error: { code: "shape", path: "" } },
              }),
            );
          };
        });
      }
    };
  });
  const probe = (script: "hold" | "release") =>
    page.evaluate((action) => {
      const p = (
        window as unknown as {
          pendingProbe: { hold: boolean; release: () => void };
        }
      ).pendingProbe;
      if (action === "hold") p.hold = true;
      else p.release();
    }, script);
  await page.goto("./#rules/openfdd.reset-1");
  await page
    .getByLabel("Original raw JSON request", { exact: true })
    .fill(resetTrimCases.find((c) => c.caseId === "R-fault")!.requestJson);
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  const region = page.locator('[aria-label="Exact native RESET/TRIM result"]');
  await expect(region).toHaveAttribute("data-view-index", "0");
  const text = await region.locator("tbody").first().textContent();
  const witness = await readyFindWitness(region);
  await probe("hold");
  await page.locator("#reset-trim-confirm_min").fill("60");
  await expect(region).toHaveAttribute("aria-hidden", "true");
  await expect(region).toHaveAttribute("inert", "");
  await assertPendingConcealment(page, region, witness, info);
  expect(await region.getAttribute("data-token")).toBeNull();
  expect(await region.getAttribute("data-view-index")).toBeNull();
  await expect(
    region.locator("[data-native-row], [data-summary-row]"),
  ).toHaveCount(0);
  expect(await region.locator("tbody").first().textContent()).toBe(text);
  await expect(
    page.getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    }),
  ).toBeDisabled();
  await page.waitForFunction(
    () =>
      (window as unknown as { pendingProbe: { ready: boolean } }).pendingProbe
        .ready,
  );
  await probe("release");
  await expect(page.getByRole("alert")).toContainText("shape");
  await expect(region).toHaveCSS("display", "none");
  expect(
    (await region.locator("tbody").allTextContents()).join("").trim(),
  ).toBe("");
  await page
    .getByRole("button", { name: "Clear RESET/TRIM session", exact: true })
    .click();
  await expect(
    page.getByLabel("Original raw JSON request", { exact: true }),
  ).toHaveValue("");
  await expect(region).toBeHidden();
  await expect(region).toHaveCSS("display", "none");
  await expect(
    region.locator("[data-native-row], [data-summary-row]"),
  ).toHaveCount(0);
});
