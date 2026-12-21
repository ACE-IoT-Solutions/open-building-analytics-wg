import { expect, test } from "@playwright/test";
import { writeFileSync } from "node:fs";
import { resetTrimCohort as cohort } from "./reset-trim-fixtures";
import {
  observeResetTrimWorker,
  resetTrimTransport,
} from "./reset-trim-preview-client";
test.beforeEach(({ page }) => observeResetTrimWorker(page));
test("both native RESET/TRIM true2000-row workers meet 8ms launch budget", async ({
  page,
}, info) => {
  await page.goto("./#rules/openfdd.reset-1");
  const evidence = await resetTrimTransport(
    page,
    async (Engine, fixtures) => {
      const rows = [];
      for (const fixture of fixtures) {
        const engine = new Engine(),
          measured = [];
        for (let index = 0; index < 30; index++) {
          const text = JSON.stringify({
            ...fixture.request,
            parameters: {
              ...fixture.request.parameters,
              confirm_min: index % 2 ? 0 : 60,
            },
          });
          const began = performance.now();
          const snapshot = await engine.evaluate(fixture.ruleId, text);
          const elapsed = performance.now() - began;
          if (snapshot.timelineCount !== 2000)
            throw new Error("Full2000rows required");
          if (index >= 5) measured.push(elapsed);
        }
        engine.close();
        const sorted = [...measured].sort((a, b) => a - b);
        rows.push({
          ruleId: fixture.ruleId,
          rows: 2000,
          warmups: 5,
          samples: 25,
          measured,
          median: sorted[12],
          p95: sorted[23],
          budgetMs: 8,
          targetMs: 5,
        });
      }
      return rows;
    },
    ["openfdd.reset-1", "openfdd.trim-1"].map((id) => cohort(id, 2000)),
  );
  const file = info.outputPath("worker-2000.json");
  writeFileSync(file, JSON.stringify(evidence, null, 2));
  await info.attach("worker2000", {
    path: file,
    contentType: "application/json",
  });
  for (const row of evidence) expect(row.p95, row.ruleId).toBeLessThan(8);
});
test("RESET/TRIM parameter-to-complete200-row table meets 33.3ms launch budget", async ({
  page,
}, info) => {
  const fixture = cohort("openfdd.reset-1", 2000);
  await page.goto("./#rules/openfdd.reset-1");
  await expect(
    page.getByRole("button", {
      name: "Evaluate native RESET/TRIM",
      exact: true,
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Original raw JSON request", { exact: true })
    .fill(JSON.stringify(fixture.request));
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  const view = page.getByRole("region", {
    name: "Exact native RESET/TRIM result",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  const expected = await resetTrimTransport(
    page,
    async (Engine, fixture) => {
      const engine = new Engine();
      const values = [];
      for (const confirm_min of [0, 60]) {
        const snap = await engine.evaluate(
          fixture.ruleId,
          JSON.stringify({
            ...fixture.request,
            parameters: { ...fixture.request.parameters, confirm_min },
          }),
        );
        values.push((await engine.window(snap.token, "timeline", 0, 200)).rows);
      }
      engine.close();
      return values;
    },
    fixture,
  );
  const evidence = await page.evaluate(async (expected) => {
    const root = document.querySelector("#reset-trim-workspace")!,
      input = document.querySelector<HTMLInputElement>(
        "#reset-trim-confirm_min",
      )!,
      measured = [];
    const keys = [
      "equipment_id",
      "timestamp_utc",
      "held_seconds",
      "gap_after",
      "proof_active",
      "raw_fault",
      "streak_elapsed",
      "confirmed",
    ];
    for (let index = 0; index < 20; index++) {
      const select = index % 2;
      const elapsed = await new Promise<number>((resolve, reject) =>
        requestAnimationFrame(() => {
          const before = root
            .querySelector("[data-view-index]")
            ?.getAttribute("data-token");
          const began = performance.now();
          const timeout = setTimeout(() => {
            observer.disconnect();
            reject(new Error("Complete native table update timed out"));
          }, 2000);
          const observer = new MutationObserver(() => {
            const ended = performance.now();
            const view = root.querySelector('[data-view-index="0"]');
            if (!view || view.getAttribute("data-token") === before) return;
            const rows = [...view.querySelectorAll("[data-native-row]")];
            if (rows.length !== 200) return;
            for (let row = 0; row < 200; row++) {
              const cells = [...rows[row].querySelectorAll("td")];
              if (cells.length !== 9 || cells[0].textContent !== String(row))
                return;
              for (let key = 0; key < keys.length; key++) {
                const value = (
                  expected[select][row] as unknown as Record<string, unknown>
                )[keys[key]];
                if (cells[key + 1].textContent !== String(value)) return;
              }
            }
            observer.disconnect();
            clearTimeout(timeout);
            resolve(ended - began);
          });
          observer.observe(root, {
            subtree: true,
            childList: true,
            attributes: true,
          });
          input.value = select === 0 ? "0" : "60";
          input.dispatchEvent(new Event("input", { bubbles: true }));
        }),
      );
      measured.push(elapsed);
    }
    const sorted = [...measured].sort((a, b) => a - b);
    return {
      rows: 2000,
      visibleConsecutiveRows: 200,
      warmups: 0,
      samples: 20,
      measured,
      median: sorted[10],
      p95: sorted[18],
      budgetMs: 33.3,
      targetMs: 16.7,
    };
  }, expected);
  const file = info.outputPath("ui-2000.json");
  writeFileSync(file, JSON.stringify(evidence, null, 2));
  await info.attach("ui2000", { path: file, contentType: "application/json" });
  expect(evidence.p95).toBeLessThan(33.3);
});
test("full100k native JSON capacity keeps both UI tables bounded and every row reachable", async ({
  page,
}, info) => {
  test.setTimeout(120000);
  const fixture = cohort("openfdd.trim-1", 100000);
  await page.goto("./#rules/openfdd.trim-1");
  await expect(
    page.getByRole("button", {
      name: "Evaluate native RESET/TRIM",
      exact: true,
    }),
  ).toBeEnabled();
  const requests: string[] = [];
  page.on("request", (r) => {
    if (!/^(blob|data):/.test(r.url())) requests.push(r.url());
  });
  await page
    .getByLabel("Caller-owned JSON request file", { exact: true })
    .setInputFiles({
      name: "caller100k.json",
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(fixture.request)),
    });
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  const view = page.getByRole("region", {
    name: "Exact native RESET/TRIM result",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0", {
    timeout: 60000,
  });
  await expect(view.locator("[data-native-row]")).toHaveCount(200);
  await page
    .getByLabel("Original response row index", { exact: true })
    .fill("99999");
  await expect(view).toHaveAttribute("data-view-index", "99999");
  await expect(view.locator('[data-native-row="99999"]')).toContainText(
    fixture.request.history[99999].timestamp_utc,
  );
  const pending = page.waitForEvent("download");
  await page
    .getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    })
    .click();
  const path = (await (await pending).path())!;
  const { readFileSync } = await import("node:fs");
  const value = JSON.parse(readFileSync(path, "utf8"));
  expect(value.timeline).toHaveLength(100000);
  expect(value.source_summary).toHaveLength(1);
  expect(requests).toEqual([]);
  const file = info.outputPath("capacity.json");
  writeFileSync(
    file,
    JSON.stringify(
      {
        rows: value.timeline.length,
        visibleRows: await view.locator("[data-native-row]").count(),
        lastTimestamp: value.timeline[99999].timestamp_utc,
        summaryCount: value.source_summary.length,
        outboundRequests: requests.length,
      },
      null,
      2,
    ),
  );
  await info.attach("capacity", {
    path: file,
    contentType: "application/json",
  });
});
