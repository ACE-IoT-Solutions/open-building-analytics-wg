import { test, expect } from "@playwright/test";
import type { Catalog } from "../src/lib/catalog";
import {
  readdirSync,
  readFileSync,
  mkdtempSync,
  rmSync,
  mkdirSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join } from "node:path";
import { retainWorkerBenchmark } from "./benchmark-receipt";
import { expectEveryConformanceReason } from "./conformance-page";

import { pythonDiagnostics } from "./python-diagnostics";

let referenceDiagnostics: ReturnType<typeof pythonDiagnostics>;
test.beforeAll(() => {
  // Generate the complete fresh oracle once, outside browser interaction deadlines.
  // Worker and DOM performance cohorts retain their independent 5ms/16.7ms gates.
  test.setTimeout(120_000);
  referenceDiagnostics = [
    ...pythonDiagnostics("g36.mzvav.*"),
    ...pythonDiagnostics("oba.sensor.flatline"),
  ];
});

function hasRustImplementation(card: {
  implementations: { rust: { path: string | null; status: string } };
}) {
  const rust = card.implementations.rust;
  return Boolean(rust.path) && rust.status !== "not_implemented";
}

function vectorCases(root = resolve("..", "rules")) {
  const result: {
    ruleId: string;
    id: string;
    input: { timestamps: number[]; columns: Record<string, (number | null)[]> };
    params: Record<string, number>;
    expected: unknown;
  }[] = [];
  function visit(directory: string) {
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      const path = resolve(directory, entry.name);
      if (entry.isDirectory()) visit(path);
      else if (entry.name === "card.yaml") {
        const card = JSON.parse(readFileSync(path, "utf8"));
        if (
          !hasRustImplementation(card) ||
          card.specVersion !== "0.2.0" ||
          (card.pipeline && "profile" in card.pipeline)
        )
          continue;
        for (const name of readdirSync(resolve(directory, "vectors"))) {
          const folder = resolve(directory, "vectors", name);
          const info = JSON.parse(
            readFileSync(resolve(folder, "case.json"), "utf8"),
          );
          const [header, ...lines] = readFileSync(
            resolve(folder, "input.csv"),
            "utf8",
          )
            .trim()
            .split(/\r?\n/)
            .map((line) => line.split(","));
          const timestamps = lines.map((line) => Date.parse(line[0]) / 1000);
          const columns = Object.fromEntries(
            header
              .slice(1)
              .map((role, index) => [
                role,
                lines.map((line) =>
                  line[index + 1] === "" ? null : Number(line[index + 1]),
                ),
              ]),
          );
          result.push({
            ruleId: card.id,
            id: info.id,
            input: { timestamps, columns },
            params: info.params || {},
            expected: JSON.parse(
              readFileSync(resolve(folder, "expected.json"), "utf8"),
            ),
          });
        }
      }
    }
  }
  visit(root);
  return result;
}

test("native vector admission excludes missing Rust and retains declared implementations", () => {
  const root = mkdtempSync(join(tmpdir(), "oba-native-admission-"));
  const fixtures: [string, string | null, string][] = [
    ["absent", null, "not_implemented"],
    ["pending", "kernel.rs", "not_implemented"],
    ["claimed", "kernel.rs", "implemented"],
    ["verified", "kernel.rs", "verified"],
  ];
  try {
    // Discovery-only fixtures, not conformance oracles or catalog entries.
    for (const [id, path, status] of fixtures) {
      const folder = resolve(root, id, "vectors", "case");
      mkdirSync(folder, { recursive: true });
      writeFileSync(
        resolve(root, id, "card.yaml"),
        JSON.stringify({
          id,
          specVersion: "0.2.0",
          implementations: { rust: { path, status } },
        }),
      );
      writeFileSync(join(folder, "case.json"), '{"id":"case","params":{}}');
      writeFileSync(
        join(folder, "input.csv"),
        "timestamp_utc,x\n2026-01-01T00:00:00Z,1\n",
      );
      writeFileSync(join(folder, "expected.json"), "{}");
    }
    expect(
      vectorCases(root)
        .map((item) => item.ruleId)
        .sort(),
    ).toEqual(["claimed", "verified"]);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test("actual browser worker matches every independent vector and meets warm performance budget", async ({
  page,
}, testInfo) => {
  let workerUrl = "";
  page.on("request", (request) => {
    if (/engine\.worker.*\.js/.test(request.url())) workerUrl = request.url();
  });
  await page.goto("/#rules/g36.mzvav.fc01");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  expect(workerUrl).not.toBe("");
  const vectors = vectorCases();
  expect(vectors).toHaveLength(1005);
  const expectedDiagnostics = referenceDiagnostics;
  const evidence = await page.evaluate(
    async ({ url, cases }) => {
      const worker = new Worker(url, { type: "module" });
      let nextId = 0;
      const evaluate = (
        ruleId: string,
        input: {
          timestamps: Float64Array;
          columns: Record<string, Float64Array>;
        },
        params: Record<string, number>,
      ) =>
        new Promise<{
          raw: Int8Array;
          confirmed: Int8Array;
          summary: unknown;
          diagnostics: Record<string, Float64Array>;
        }>((resolve, reject) => {
          const requestId = ++nextId;
          worker.onmessage = ({ data }) =>
            data.error ? reject(new Error(data.error)) : resolve(data.result);
          worker.onerror = (event) => reject(new Error(event.message));
          worker.postMessage({
            type: "run",
            requestId,
            ruleId,
            input,
            params,
          });
        });
      const outputs = [];
      for (const item of cases) {
        const input = {
          timestamps: Float64Array.from(item.input.timestamps),
          columns: Object.fromEntries(
            Object.entries(item.input.columns).map(([key, values]) => [
              key,
              Float64Array.from(values.map((value) => value ?? NaN)),
            ]),
          ),
        };
        const output = await evaluate(item.ruleId, input, item.params);
        const decode = (values: Int8Array) =>
          Array.from(values, (value) => (value < 0 ? null : Boolean(value)));
        outputs.push({
          id: item.id,
          ruleId: item.ruleId,
          diagnostics: Object.fromEntries(
            Object.entries(output.diagnostics).map(([key, values]) => [
              key,
              Array.from(values, (value) =>
                Number.isFinite(value) ? value : null,
              ),
            ]),
          ),
          actual: {
            raw: decode(output.raw),
            confirmed: decode(output.confirmed),
            summary: output.summary,
          },
        });
      }
      const count = 2000;
      const input = {
        timestamps: Float64Array.from(
          { length: count },
          (_, index) => index * 60,
        ),
        columns: {
          discharge_air_static_pressure: new Float64Array(count).fill(200),
          discharge_air_static_pressure_setpoint: new Float64Array(count).fill(
            250,
          ),
          supply_fan_speed_command: new Float64Array(count).fill(100),
          supply_fan_operating_status: new Float64Array(count).fill(1),
          zone_group_mode_last_changed_at: new Float64Array(count).fill(0),
        },
      };
      const times = [];
      for (let iteration = 0; iteration < 30; iteration++) {
        const start = performance.now();
        await evaluate("g36.mzvav.fc01", input, {});
        if (iteration >= 5) times.push(performance.now() - start);
      }
      worker.terminate();
      const measured = [...times];
      times.sort((a, b) => a - b);
      return { outputs, measured, median: times[12], p95: times[23] };
    },
    { url: workerUrl, cases: vectors },
  );
  for (let index = 0; index < vectors.length; index++)
    expect(
      evidence.outputs[index].actual,
      `${vectors[index].ruleId}/${vectors[index].id}`,
    ).toEqual(vectors[index].expected);
  for (const item of evidence.outputs) {
    const python = expectedDiagnostics.find(
      (row) => row.ruleId === item.ruleId && row.caseId === item.id,
    );
    expect(
      python,
      `${item.ruleId}/${item.id} Python diagnostics present`,
    ).toBeDefined();
    expect(
      item.diagnostics,
      `${item.ruleId}/${item.id} operand parity with Python`,
    ).toEqual(python!.diagnostics);
  }
  console.log(
    `Browser worker: ${vectors.length} vectors; 2000 samples median ${evidence.median.toFixed(2)}ms p95 ${evidence.p95.toFixed(2)}ms`,
  );
  await retainWorkerBenchmark(testInfo, {
    measured: evidence.measured,
    median: evidence.median,
    p95: evidence.p95,
  });
  expect(evidence.p95).toBeLessThan(5);
});

test("numeric scrubbers show actual Python-matching processed operands", async ({
  page,
}) => {
  for (const ruleId of [
    "g36.mzvav.fc01",
    "g36.mzvav.fc04",
    "oba.sensor.flatline",
  ]) {
    const diagnostics = referenceDiagnostics;
    await page.goto(`/#rules/${ruleId}`);
    await expect(page.getByRole("status")).toContainText("fault seconds");
    const values = diagnostics.find(
      (row) => row.ruleId === ruleId && row.caseId === "fault",
    )!.diagnostics;
    const count = Object.values(values)[0].length;
    for (const index of [0, 2, count - 1]) {
      await page.getByLabel("Inspect sample").fill(String(index));
      const table = page.getByRole("table", {
        name: "Actual inputs and processed operands at the selected sample",
      });
      for (const [quantity, series] of Object.entries(values)) {
        const row = table.getByRole("row").filter({
          has: page.getByRole("cell", { name: quantity, exact: true }),
        });
        await expect(row.getByRole("cell").nth(1)).toHaveText(
          series[index] === null
            ? "unknown / window warmup"
            : String(series[index]),
        );
      }
    }
  }
});

test("sparse timer examples draw the full elapsed confirmed fault band", async ({
  page,
}) => {
  for (const item of vectorCases().filter((vector) =>
    vector.id.startsWith("sparse-"),
  )) {
    await page.goto(`/#rules/${item.ruleId}`);
    await expect(page.getByRole("status")).toContainText("fault seconds");
    await page
      .getByRole("combobox", { name: "Example", exact: true })
      .selectOption(item.id);
    const expected = item.expected as { summary: { faultSeconds: number } };
    await expect(page.getByRole("status")).toContainText(
      `${expected.summary.faultSeconds} fault seconds`,
    );
    const chart = page.getByRole("img", {
      name: /held-forward trend and raw and confirmed fault bands/,
    });
    // Test display geometry only: the fixed690-unit horizontal plot spans the original time extent.
    const faultWidth = await chart
      .locator('path[data-band="confirmed"][fill="#f6511d"]')
      .evaluateAll((paths) =>
        paths.reduce(
          (total, path) =>
            total +
            Array.from(
              path
                .getAttribute("d")!
                .matchAll(/M([-\d.e+]+),240h([-\d.e+]+)v25h([-\d.e+]+)Z/g),
            ).reduce((sum, segment) => sum + Number(segment[2]), 0),
          0,
        ),
      );
    const duration = item.input.timestamps.at(-1)! - item.input.timestamps[0];
    expect(
      (faultWidth / 690) * duration,
      `${item.ruleId}/${item.id} visible fault duration`,
    ).toBeCloseTo(expected.summary.faultSeconds, 6);
  }
});

function sourceCard(ruleId: string) {
  const directory = resolve(
    "..",
    "rules",
    ruleId.startsWith("g36.") ? "g36.mzvav" : "oba",
    ruleId.startsWith("g36.") ? ruleId.split(".").at(-1)! : "sensor-flatline",
  );
  return {
    directory,
    card: JSON.parse(readFileSync(resolve(directory, "card.yaml"), "utf8")),
  };
}

test("language tabs support keyboard selection, honest gaps and exact source clipboard copies", async ({
  page,
  context,
  request,
}) => {
  const catalog: Catalog = await (await request.get("/rules.json")).json();
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  for (const ruleId of [
    "g36.mzvav.fc01",
    "g36.mzvav.fc04",
    "oba.sensor.flatline",
  ]) {
    const { card } = sourceCard(ruleId);
    const evidence = catalog.rules.find(
      (rule) => rule.id === ruleId,
    )!.verification;
    await page.goto(`/#rules/${ruleId}`);
    const python = page.getByRole("tab", { name: "python", exact: true });
    await python.focus();
    await python.press("End");
    await expect(
      page.getByRole("tab", { name: "cdl", exact: true }),
    ).toBeFocused();
    await expect(page.getByRole("tabpanel")).toContainText(
      evidence.cdl.status.replaceAll("_", " "),
    );
    await page.getByRole("tab", { name: "cdl", exact: true }).press("Home");
    await expect(python).toBeFocused();
    await python.press("ArrowRight");
    await expect(
      page.getByRole("tab", { name: "rust", exact: true }),
    ).toHaveAttribute("aria-selected", "true");
    for (const language of Object.keys(card.implementations).filter(
      (name) => card.implementations[name].path,
    )) {
      await page.getByRole("tab", { name: language, exact: true }).click();
      await expect(page.getByRole("tabpanel")).toContainText(
        evidence[language].status.replaceAll("_", " "),
      );
      await page
        .getByRole("button", { name: "Copy code", exact: true })
        .click();
      expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
        readFileSync(
          resolve("..", card.implementations[language].path),
          "utf8",
        ),
      );
    }
    for (const language of Object.keys(card.implementations).filter(
      (name) => !card.implementations[name].path,
    )) {
      await page.getByRole("tab", { name: language, exact: true }).click();
      await expect(page.getByRole("tabpanel")).toContainText(
        "No native implementation evidence.",
      );
      await expect(
        page.getByRole("button", { name: "Copy code", exact: true }),
      ).toHaveCount(0);
    }
  }
});

test("download links preserve exact source vector bytes and symbols link to their points and parameters", async ({
  page,
}) => {
  for (const ruleId of [
    "g36.mzvav.fc01",
    "g36.mzvav.fc04",
    "oba.sensor.flatline",
  ]) {
    const { directory, card } = sourceCard(ruleId);
    await page.goto(`/#rules/${ruleId}`);
    await expect(page.getByRole("status")).toContainText("fault seconds");
    const symbols = page.getByRole("table", { name: "Symbols and quantities" });
    const roleIndex = card.math.symbols.findIndex(
      (symbol: { role?: string }) => symbol.role,
    );
    const role = card.math.symbols[roleIndex].role;
    await symbols
      .getByRole("row")
      .nth(roleIndex + 1)
      .hover();
    await expect(page.locator(`#point-${role}`)).toHaveClass(
      /point-highlighted/,
    );
    const parameterIndex = card.math.symbols.findIndex(
      (symbol: { parameter?: string }) => symbol.parameter,
    );
    const parameter = card.math.symbols[parameterIndex].parameter;
    await symbols
      .getByRole("row")
      .nth(parameterIndex + 1)
      .focus();
    const parameterTable = page
      .getByRole("columnheader", { name: "Parameter", exact: true })
      .locator("xpath=ancestor::table");
    const definitionIndex = card.parameters.findIndex(
      (item: { name: string }) => item.name === parameter,
    );
    await expect(
      parameterTable.getByRole("row").nth(definitionIndex + 1),
    ).toHaveClass(/point-highlighted/);
    for (const filename of ["input.csv", "case.json", "expected.json"]) {
      const link = page.locator(
        `a[href="./vectors/${ruleId}/fault/${filename}"]`,
      );
      const pending = page.waitForEvent("download");
      await link.click();
      const download = await pending;
      const path = await download.path();
      expect(readFileSync(path!)).toEqual(
        readFileSync(resolve(directory, "vectors/fault", filename)),
      );
    }
  }
});

test("conformance page exposes build and upstream identities and every language reason", async ({
  page,
}) => {
  const matrix = JSON.parse(
    readFileSync(resolve("public/conformance.json"), "utf8"),
  );
  await page.goto("/#conformance");
  await expect(
    page.getByRole("heading", { name: "Conformance evidence" }),
  ).toBeVisible();
  await expect(page.locator("main")).toContainText(
    `Spec ${matrix.specVersion}`,
  );
  await expect(page.locator("main")).toContainText(matrix.buildCommit);
  await expect(
    page.getByRole("link", { name: new RegExp(matrix.upstream.commit) }),
  ).toHaveAttribute("href", new RegExp(`/tree/${matrix.upstream.commit}$`));
  await expectEveryConformanceReason(page, matrix);
});
