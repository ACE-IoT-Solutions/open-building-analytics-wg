import { expect, test } from "@playwright/test";
import { writeFileSync } from "node:fs";
import { scheduleCohort, scheduleIds } from "./schedule-runtime-fixtures";
import {
  observeScheduleRuntimeWorker,
  scheduleRuntimeTransport,
} from "./schedule-runtime-preview-client";
test.beforeEach(({ page }) => observeScheduleRuntimeWorker(page));
for (const slug of scheduleIds) {
  test(`${slug} true2000 worker8ms and source-to-completeDOM33.3ms launch budgets`, async ({
    page,
  }, info) => {
    test.setTimeout(120000);
    const fixture = scheduleCohort(slug, 2000);
    await page.goto("./#rules/" + fixture.ruleId);
    await page
      .getByLabel("Complete source request, including parameters")
      .fill(JSON.stringify(fixture.request));
    await page
      .getByRole("button", { name: "Evaluate in native WASM", exact: true })
      .click();
    await expect(
      page
        .getByRole("region", {
          name: "Native schedule runtime result",
          exact: true,
        })
        .locator("tbody tr"),
    ).toHaveCount(200);
    const worker = await scheduleRuntimeTransport(
      page,
      async (Engine, fixture) => {
        const engine = new Engine(),
          measured = [];
        await engine.boot(fixture.ruleId);
        for (let i = 0; i < 30; i++) {
          const requestJson = JSON.stringify({
            ...fixture.request,
            equipment: {
              ...fixture.request.equipment,
              id: "fresh-worker-" + i,
            },
            timestampsUtc: fixture.request.timestampsUtc.map((timestamp) =>
              new Date(Date.parse(timestamp) + (i + 1) * 300000)
                .toISOString()
                .replace("Z", "000Z"),
            ),
          });
          const began = performance.now();
          const snapshot = await engine.evaluate(fixture.ruleId, requestJson);
          const elapsed = performance.now() - began;
          if (snapshot.count !== 2000)
            throw new Error("Complete2000source rows required");
          if (i >= 5) measured.push(elapsed);
        }
        engine.close();
        const sorted = [...measured].sort((a, b) => a - b);
        return {
          measured,
          warmups: 5,
          samples: 25,
          rows: 2000,
          median: sorted[12],
          p95: sorted[23],
          budgetMs: 8,
          targetMs: 5,
        };
      },
      fixture,
    );
    // This workspace has a complete-source textarea and explicit Evaluate action.
    // Include the user source change, invalidation, native batch, all fields and200DOMrows.
    // Hand expected values come from the constant-OFF cohort, never another native run.
    const ui = await page.evaluate(async (fixture) => {
      const root = document.querySelector(".schedule-runtime")!;
      const textarea = root.querySelector("textarea")!;
      const button = [...root.querySelectorAll("button")].find(
        (b) => b.textContent?.trim() === "Evaluate in native WASM",
      )!;
      const measured: number[] = [];
      for (let i = 0; i < 20; i++) {
        const equipmentId = "fresh-ui-" + i;
        const timestampsUtc = fixture.request.timestampsUtc.map((timestamp) =>
          new Date(Date.parse(timestamp) + (i + 1) * 300000)
            .toISOString()
            .replace("Z", "000Z"),
        );
        const requestJson = JSON.stringify({
          ...fixture.request,
          equipment: { ...fixture.request.equipment, id: equipmentId },
          timestampsUtc,
        });
        measured.push(
          await new Promise<number>((resolve, reject) =>
            requestAnimationFrame(() => {
              const began = performance.now();
              const timeout = setTimeout(() => {
                observer.disconnect();
                reject(new Error("Complete200row allfield DOM timed out"));
              }, 10000);
              const observer = new MutationObserver(() => {
                const ended = performance.now();
                const view = root.querySelector(
                  '[aria-label="Native schedule runtime result"]',
                );
                if (
                  !view?.querySelector("p")?.textContent?.includes(equipmentId)
                )
                  return;
                const rows = [...view.querySelectorAll("tbody tr")];
                const fields = [...view.querySelectorAll("thead th")].map(
                  (th) => th.textContent!.trim(),
                );
                if (rows.length !== 200 || fields.length !== 5) return;
                const expected = {
                  ...fixture.expected.trace,
                  timestampUtc: timestampsUtc,
                } as Record<string, unknown[]>;
                if (fields.some((field) => !(field in expected))) return;
                for (let row = 0; row < 200; row++) {
                  const cells = [...rows[row].querySelectorAll("td")];
                  if (
                    cells.length !== 5 ||
                    fields.some(
                      (field, j) =>
                        cells[j].textContent !==
                        JSON.stringify(expected[field][row]),
                    )
                  )
                    return;
                }
                observer.disconnect();
                clearTimeout(timeout);
                resolve(ended - began);
              });
              observer.observe(root, {
                subtree: true,
                childList: true,
                attributes: true,
                characterData: true,
              });
              textarea.value = requestJson;
              textarea.dispatchEvent(new Event("input", { bubbles: true }));
              // Flush the actual user-input invalidation before clicking the visible action.
              queueMicrotask(() => button.click());
            }),
          ),
        );
      }
      const sorted = [...measured].sort((a, b) => a - b);
      return {
        measured,
        warmups: 0,
        samples: 20,
        rows: 2000,
        visibleRows: 200,
        fields: 5,
        median: sorted[10],
        p95: sorted[18],
        budgetMs: 33.3,
        targetMs: 16.7,
      };
    }, fixture);
    const evidence = { ruleId: fixture.ruleId, worker, ui };
    const path = info.outputPath("native-performance.json");
    writeFileSync(path, JSON.stringify(evidence, null, 2));
    await info.attach("native-performance", {
      path,
      contentType: "application/json",
    });
    expect(worker.p95).toBeLessThan(8);
    expect(ui.p95).toBeLessThan(33.3);
  });
}
