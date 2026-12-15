import { test, expect } from "@playwright/test";
import { createHash } from "node:crypto";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
import { c6Cards, c6Cases } from "./aircx-native-fixtures";
import { exampleFrame, exactJson } from "../src/lib/aircx/transport";
const cases = c6Cases();
const sample = cases.find(
  (item) =>
    item.conditionId === "aircx.hw.low-water-delta-t" &&
    item.id ===
      c6Cards.find((card) => card.id === item.conditionId).workedExample,
)!;
async function ready(
  page: import("@playwright/test").Page,
  id = sample.conditionId,
) {
  await page.goto(`./#rules/${id}`);
  await expect(
    page.getByRole("region", { name: "Native C6 workspace", exact: true }),
  ).toContainText("Temporary Rust-only capability overlay");
  await expect(
    page.getByRole("button", { name: "Evaluate native C6", exact: true }),
  ).toBeEnabled();
}
test("actual C6 worker preserves all454 literal full-ten-field native results", async ({
  page,
}) => {
  test.setTimeout(180000);
  expect(cases).toHaveLength(454);
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("aircx.worker")) url = worker.url();
  });
  await ready(page);
  expect(url).not.toBe("");
  const proof = await page.evaluate(
    async ({ url, cases }) => {
      const worker = new Worker(url, { type: "module" });
      let id = 0;
      const call = (request: object) =>
        new Promise<{ result?: unknown; error?: unknown }>((resolve) => {
          worker.onmessage = ({ data }) => resolve(data);
          worker.postMessage({ ...request, id: ++id });
        });
      function compare(a: unknown, b: unknown, path = ""): string | null {
        if (typeof a !== typeof b) return path + ":type";
        if (
          a === null ||
          b === null ||
          typeof a !== "object" ||
          typeof b !== "object"
        )
          return Object.is(a, b) ? null : path + ":value";
        if (Array.isArray(a) !== Array.isArray(b)) return path + ":array";
        const x = a as Record<string, unknown>,
          y = b as Record<string, unknown>;
        const keys = Object.keys(x).sort();
        if (JSON.stringify(keys) !== JSON.stringify(Object.keys(y).sort()))
          return path + ":keys";
        for (const key of keys) {
          const failure = compare(x[key], y[key], `${path}/${key}`);
          if (failure) return failure;
        }
        return null;
      }
      const failures = [];
      try {
        for (const item of cases) {
          const response = await call({
            type: "evaluate",
            conditionId: item.conditionId,
            requestJson: item.requestJson,
          });
          if (response.error) {
            failures.push({ id: item.id, error: response.error });
            continue;
          }
          const token = (response.result as { token: string }).token;
          const snapshot = await call({ type: "export", token });
          const actual = JSON.parse(
            (snapshot.result as { resultJson: string }).resultJson,
          );
          const difference = compare(actual, item.expected);
          if (difference) failures.push({ id: item.id, difference });
        }
      } finally {
        worker.terminate();
      }
      return { count: cases.length, failures };
    },
    {
      url,
      cases: cases.map(({ id, conditionId, requestJson, expected }) => ({
        id,
        conditionId,
        requestJson,
        expected,
      })),
    },
  );
  expect(proof).toEqual({ count: 454, failures: [] });
});
test("all17 rule pages expose an actual native completed-window workspace", async ({
  page,
}) => {
  for (const card of c6Cards) {
    await ready(page, card.id);
    await page
      .getByRole("button", { name: "Evaluate native C6", exact: true })
      .click();
    const output = page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    });
    await expect(output).toBeVisible();
    await expect(output).toContainText(card.id);
    await expect(output).not.toContainText("fault seconds");
    for (const collection of [
      "completedRecords",
      "observationEligibility",
      "pendingState",
      "abortedBanks",
    ]) {
      await page
        .getByRole("combobox", {
          name: "Native result collection",
          exact: true,
        })
        .selectOption(collection);
      await expect(output).toContainText(collection);
    }
  }
});
test("binding and parameter edits invalidate exports and preserve typed native errors", async ({
  page,
}) => {
  await ready(page);
  const evaluate = page.getByRole("button", {
    name: "Evaluate native C6",
    exact: true,
  });
  await evaluate.click();
  await expect(
    page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    }),
  ).toBeVisible();
  const exportButton = page.getByRole("button", {
    name: "Export native C6 snapshot",
    exact: true,
  });
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    exportButton.click(),
  ]);
  const snapshot = JSON.parse(readFileSync((await download.path())!, "utf8"));
  expect(snapshot.result).toEqual(sample.expected);
  expect(snapshot.result).not.toHaveProperty("raw");
  expect(snapshot.provenance.kind).toBe("reviewed-hand-example");
  await page
    .getByRole("textbox", {
      name: "Canonical SI parameter overrides JSON",
      exact: true,
    })
    .fill('{"bad":1}');
  await expect(exportButton).toBeDisabled();
  await expect(
    page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    }),
  ).toHaveCount(0);
  await evaluate.click();
  await expect(page.getByRole("alert")).toContainText(
    "invalid_configuration at /parameters/bad",
  );
  await page
    .getByRole("textbox", {
      name: "Canonical SI parameter overrides JSON",
      exact: true,
    })
    .fill("{}");
  const binding = structuredClone(sample.definition.binding);
  binding.equipmentId = "WRONG";
  await page
    .getByRole("textbox", { name: "Explicit C6 binding JSON", exact: true })
    .fill(JSON.stringify(binding));
  await evaluate.click();
  await expect(page.getByRole("alert")).toContainText(
    "equipment_identity_mismatch",
  );
  await expect(exportButton).toBeDisabled();
});
test("qualified CSV stays local and exports actual native output with exact clock strings", async ({
  page,
  baseURL,
}) => {
  if (!baseURL)
    throw new Error("Configure an explicit same-origin test baseURL.");
  await ready(page);
  await page
    .getByRole("combobox", { name: "Input source", exact: true })
    .selectOption("csv");
  await expect(
    page.getByRole("textbox", {
      name: "Explicit C6 binding JSON",
      exact: true,
    }),
  ).toHaveValue("");
  await page
    .getByRole("textbox", { name: "Explicit C6 binding JSON", exact: true })
    .fill(exactJson(sample.definition.binding));
  await page
    .getByRole("textbox", {
      name: "Canonical SI parameter overrides JSON",
      exact: true,
    })
    .fill(exactJson(sample.definition.parameters));
  await page
    .getByRole("textbox", { name: "CSV clock column", exact: true })
    .fill("clock");
  await page
    .getByRole("combobox", { name: "CSV clock representation", exact: true })
    .selectOption("micros");
  const frame = exampleFrame(sample.definition.input);
  const quote = (value: unknown) =>
    `"${String(value ?? "").replaceAll('"', '""')}"`;
  const csv = [
    ["clock", ...frame.columns].join(","),
    ...frame.rows.map((row) =>
      [row.epochMicroseconds, ...frame.columns.map((key) => row.values[key])]
        .map(quote)
        .join(","),
    ),
  ].join("\n");
  const network: string[] = [];
  page.on("request", (request) => {
    if (!/^(data|blob):/.test(request.url())) network.push(request.url());
  });
  await page.getByLabel("Local CSV", { exact: true }).setInputFiles({
    name: "private-c6.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(csv),
  });
  await page
    .getByRole("button", { name: "Evaluate native C6", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    }),
  ).toBeVisible();
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page
      .getByRole("button", { name: "Export native C6 snapshot", exact: true })
      .click(),
  ]);
  const snapshot = JSON.parse(readFileSync((await download.path())!, "utf8"));
  expect(snapshot.result).toEqual(sample.expected);
  expect(snapshot.provenance.kind).toBe("user-supplied-csv");
  expect(snapshot.provenance.csvSha256).toBe(
    createHash("sha256").update(csv).digest("hex"),
  );
  expect(JSON.parse(snapshot.requestJson).frame.rows[0].epochMicroseconds).toBe(
    frame.rows[0].epochMicroseconds,
  );
  expect(network).toEqual([]);
  await page
    .getByRole("button", { name: "Clear C6 session", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("textbox", {
      name: "Explicit C6 binding JSON",
      exact: true,
    }),
  ).toHaveValue("");
  await expect(
    page.getByRole("button", {
      name: "Export native C6 snapshot",
      exact: true,
    }),
  ).toBeDisabled();
  expect(
    network.every((url) => new URL(url).origin === new URL(baseURL).origin),
  ).toBe(true);
});
test("C6 worker preserves typed refusals and stale snapshots", async ({
  page,
}) => {
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("aircx.worker")) url = worker.url();
  });
  await ready(page);
  const proof = await page.evaluate(
    async ({ url, sample }) => {
      const worker = new Worker(url, { type: "module" });
      let next = 0;
      const call = (request: object) =>
        new Promise<{
          result?: unknown;
          error?: { code: string; path: string };
        }>((resolve) => {
          worker.onmessage = ({ data }) => resolve(data);
          worker.postMessage({ ...request, id: ++next });
        });
      const base = JSON.parse(sample.requestJson);
      const wrongBinding = { ...base, aircx_binding: [] },
        wrongParams = { ...base, parameters: { bad: true } };
      const submicro = structuredClone(base);
      delete submicro.frame.rows[0].epochMicroseconds;
      submicro.frame.rows[0].timestampUtc = "1970-01-01T00:00:00.0000001Z";
      const mixed = structuredClone(base);
      mixed.frame.rows[1].values[mixed.aircx_binding.identityColumn] = "AHU-B";
      try {
        const records = [];
        for (const [id, conditionId, requestJson] of [
          ["unknown", "aircx.unknown", null],
          ["object", sample.conditionId, {}],
          ["bad-json", sample.conditionId, "broken"],
          ["binding", sample.conditionId, JSON.stringify(wrongBinding)],
          ["params", sample.conditionId, JSON.stringify(wrongParams)],
          ["submicro", sample.conditionId, JSON.stringify(submicro)],
          ["mixed", sample.conditionId, JSON.stringify(mixed)],
        ] as [string, string, unknown][]) {
          const value = await call({
            type: "evaluate",
            conditionId,
            requestJson,
          });
          records.push({
            id,
            error: value.error,
            hasResult: value.result !== undefined,
          });
        }
        const valid = await call({
          type: "evaluate",
          conditionId: sample.conditionId,
          requestJson: sample.requestJson,
        });
        const token = (valid.result as { token: string }).token;
        await call({ type: "clear" });
        const stale = await call({ type: "export", token });
        return { records, staleError: stale.error };
      } finally {
        worker.terminate();
      }
    },
    {
      url,
      sample: {
        conditionId: sample.conditionId,
        requestJson: sample.requestJson,
      },
    },
  );
  expect(proof.records).toEqual([
    {
      id: "unknown",
      error: { code: "unknown_rule", path: "/conditionId" },
      hasResult: false,
    },
    {
      id: "object",
      error: { code: "invalid_shape", path: "/request" },
      hasResult: false,
    },
    {
      id: "bad-json",
      error: { code: "invalid_shape", path: "/request" },
      hasResult: false,
    },
    {
      id: "binding",
      error: { code: "invalid_configuration", path: "/binding" },
      hasResult: false,
    },
    {
      id: "params",
      error: { code: "invalid_configuration", path: "/parameters/bad" },
      hasResult: false,
    },
    {
      id: "submicro",
      error: { code: "invalid_timestamp", path: "/input/rows/0/timestamp" },
      hasResult: false,
    },
    {
      id: "mixed",
      error: {
        code: "mixed_equipment",
        path: "/input/rows/1/values/equipment_id",
      },
      hasResult: false,
    },
  ]);
  expect(proof.staleError).toEqual({
    code: "stale_snapshot",
    path: "/snapshotToken",
  });
});
for (const theme of ["light", "dark"])
  test(`390px ${theme} C6 native records are readable and keyboard accessible`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.addInitScript(
      (value) => localStorage.setItem("oba-theme", value),
      theme,
    );
    await ready(page);
    await page
      .getByRole("button", { name: "Evaluate native C6", exact: true })
      .click();
    const record = page.getByRole("region", {
      name: "Selected native C6 record",
      exact: true,
    });
    await expect(record).toContainText('"collectorId"');
    await record.focus();
    await expect(record).toBeFocused();
    await page.keyboard.press("ArrowRight");
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
    const audit = await new AxeBuilder({ page }).analyze();
    expect(
      audit.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact || ""),
      ),
    ).toEqual([]);
  });
