import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

test("compiled worker refuses unitary metadata before invalid numerical input", async ({
  page,
}) => {
  let workerUrl = "";
  page.on("request", (request) => {
    if (/engine\.worker.*\.js/.test(request.url())) workerUrl = request.url();
  });
  await page.goto("./#rules/g36.mzvav.fc01");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  expect(workerUrl).not.toBe("");
  const evidence = await page.evaluate(async (url) => {
    const worker = new Worker(url, { type: "module" });
    let requestId = 0;
    const call = (request: object) =>
      new Promise<{ result?: unknown; error?: string }>((resolve) => {
        worker.onmessage = ({ data }) => resolve(data);
        worker.postMessage({ ...request, requestId: ++requestId });
      });
    try {
      const listed = await call({ type: "list" });
      const cards = (
        listed.result as { id: string; pipeline: { unitary?: unknown } }[]
      ).filter((card) => card.pipeline.unitary);
      const errors = [];
      for (const card of cards) {
        for (const input of [
          undefined,
          {
            timestamps: new Float64Array([NaN]),
            timestampsUtc: ["invalid-clock-before-NIM"],
            columns: { invalid: "bad" },
          },
        ]) {
          const response = await call({
            type: "run",
            ruleId: card.id,
            input,
            params: { invalid: true },
          });
          errors.push({
            id: card.id,
            error: response.error,
            hasResult: response.result !== undefined,
          });
        }
      }
      return { ids: cards.map((card) => card.id), errors };
    } finally {
      worker.terminate();
    }
  }, workerUrl);
  const ids = [
    ...Array.from(
      { length: 5 },
      (_, i) => `g36.fcu.fc${String(i + 1).padStart(2, "0")}`,
    ),
    ...Array.from(
      { length: 14 },
      (_, i) => `g36.szvav.fc${String(i + 2).padStart(2, "0")}`,
    ),
  ];
  expect(evidence.ids.sort()).toEqual(ids.sort());
  expect(evidence.errors).toHaveLength(38);
  for (const item of evidence.errors) {
    expect(item.error).toContain(
      `not_implemented: no native Rust kernel for ${item.id}`,
    );
    expect(item.hasResult).toBe(false);
  }
});

test("draft FCU metadata and exact hand downloads remain read-only", async ({
  page,
}) => {
  let workers = 0;
  page.on("worker", () => workers++);
  await page.goto("./#rules/g36.fcu.fc04");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "cooling",
  );
  await expect(page.getByRole("tabpanel")).toContainText("not implemented");
  await expect(
    page.getByRole("region", { name: "FCU native workspace", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByLabel("Qualified physical measurements diagram viewer"),
  ).toBeVisible();
  await expect(
    page.getByLabel(
      "Structural and operating-state applicability diagram viewer",
    ),
  ).toBeVisible();
  await expect(
    page.getByLabel("Independent evidence and alarm reporting diagram viewer"),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Hand vectors (native unavailable)" }),
  ).toBeVisible();
  await expect(
    page.getByRole("region", { name: "FCU native workspace", exact: true }),
  ).toContainText("Native Rust FCU evaluation is unavailable");
  await expect(
    page.getByRole("button", { name: "Evaluate native FCU", exact: true }),
  ).toHaveCount(0);
  expect(workers).toBe(0);
  const response = await page.request.get(
    "./vectors/g36.fcu.fc04/threshold/expected.json",
  );
  expect(await response.body()).toEqual(
    readFileSync(
      resolve("../rules/g36.fcu/fc04/vectors/threshold/expected.json"),
    ),
  );
  const audit = await new AxeBuilder({ page }).analyze();
  expect(
    audit.violations.filter((item) =>
      ["serious", "critical"].includes(item.impact || ""),
    ),
  ).toEqual([]);
});

for (const colorScheme of ["light", "dark"] as const) {
  test(`mobile ${colorScheme}: dedicated allowances require commissioning and refusal downloads stay typed`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.emulateMedia({ colorScheme });
    await page.goto("./#rules/g36.szvav.fc14");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(
      page.getByText("Commissioning required", { exact: true }),
    ).toHaveCount(2);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    ).toBe(true);
    await page.goto("./#rules/g36.szvav.fc06");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    const response = await page.request.get(
      "./vectors/g36.szvav.fc06/derived-missing-design-constant/expected.json",
    );
    expect(await response.json()).toEqual({
      policyId: "oba-g36-fcu-sz-60s-v1",
      error: { code: "invalid_configuration" },
    });
    const audit = await new AxeBuilder({ page }).analyze();
    expect(
      audit.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact || ""),
      ),
    ).toEqual([]);
  });
}
