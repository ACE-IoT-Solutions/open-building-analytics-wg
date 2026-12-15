/** Actual maintained worker/WASM probes, with frozen semantic transport expectations. */
import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "@playwright/test";
const [rootArg, packageArg, workerUrl, output, phase] = process.argv.slice(2);
const root = resolve(rootArg),
  pkg = resolve(packageArg);
const wasm = await import(pathToFileURL(resolve(pkg, "oba_wasm.js")).href);
await wasm.default({
  module_or_path: await readFile(resolve(pkg, "oba_wasm_bg.wasm")),
});
const requests = (
  await readFile(
    resolve(
      root,
      "docs/evidence/source-screening-native-admission/_generated/requests.jsonl",
    ),
    "utf8",
  )
)
  .trim()
  .split("\n")
  .map(JSON.parse);
const request = requests.find(
  (r) => r.ruleId === "openfdd.ahu-ducthi" && r.caseId === "fault",
);
const makeColumns = (r) =>
  Object.fromEntries(
    Object.entries(r.input.columns)
      .filter(([name]) => name !== "equipment_id")
      .map(([name, values]) => [
        name,
        Float64Array.from(values, (v) => (v === null ? NaN : v)),
      ]),
  );
const observations = [];
function errorOf(operation) {
  try {
    operation();
    return null;
  } catch (e) {
    return String(e);
  }
}
const labels = Array(3).fill(request.screeningBinding.equipmentId);
let actual = errorOf(() =>
  wasm.run_screening(
    request.ruleId,
    new Float64Array(),
    { ...makeColumns(request), equipment_id: new Float64Array([123]) },
    request.params,
    request.screeningBinding,
    labels,
    request.input.timestamps.map((t) => t.value),
  ),
);
observations.push({
  id: "reserved-numeric-equipment-column",
  pass:
    actual !== null &&
    /invalid_input/.test(actual) &&
    /\/columns\/equipment_id/.test(actual),
  actual,
});
actual = errorOf(() =>
  wasm.run_screening(
    request.ruleId,
    new Float64Array(),
    { ...makeColumns(request), "a/b~c": new Float32Array(3) },
    request.params,
    request.screeningBinding,
    labels,
    request.input.timestamps.map((t) => t.value),
  ),
);
observations.push({
  id: "dynamic-column-pointer",
  pass:
    actual !== null &&
    /invalid_input/.test(actual) &&
    /\/columns\/a~1b~0c/.test(actual),
  actual,
});
const aparCase = JSON.parse(
  await readFile(
    resolve(root, "rules/apar/r25/vectors/fault/case.json"),
    "utf8",
  ),
);
const aparCsv = (
  await readFile(
    resolve(root, "rules/apar/r25/vectors/fault/input.csv"),
    "utf8",
  )
)
  .trim()
  .split(/\r?\n/)
  .map((line) => line.split(","));
const [header, ...rows] = aparCsv;
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage();
  await page.goto(new URL("/", workerUrl).href);
  const workerEvidence = await page.evaluate(
    async ({ workerUrl, request, aparCase, header, rows }) => {
      const worker = new Worker(workerUrl, { type: "module" });
      let next = 0;
      const call = (body) =>
        new Promise((resolve, reject) => {
          const id = ++next;
          const timer = setTimeout(
            () => reject(Error("worker timeout")),
            10000,
          );
          worker.onerror = (event) => {
            clearTimeout(timer);
            reject(Error(event.message));
          };
          worker.onmessage = ({ data }) => {
            if (data.requestId !== id) return;
            clearTimeout(timer);
            resolve(data);
          };
          worker.postMessage({ ...body, requestId: id });
        });
      const equipment = header.indexOf("equipment_id"),
        clock = header.indexOf("timestamp_utc");
      const aparInput = {
        timestamps: new Float64Array(),
        timestampsUtc: rows.map((r) => r[clock]),
        ...(equipment < 0
          ? {}
          : { equipmentIds: rows.map((r) => r[equipment]) }),
        columns: Object.fromEntries(
          header.flatMap((name, i) =>
            ["timestamp_utc", "equipment_id"].includes(name)
              ? []
              : [
                  [
                    name,
                    Float64Array.from(rows, (r) =>
                      r[i] === "" ? NaN : Number(r[i]),
                    ),
                  ],
                ],
          ),
        ),
      };
      const registered = await call({
        type: "run",
        ruleId: "apar.r25",
        input: aparInput,
        params: aparCase.params,
        aparBinding: aparCase.aparBinding,
      });
      if (registered.error || !registered.inputToken)
        throw Error("APAR fixture registration failed: " + registered.error);
      const failed = await call({
        type: "run",
        ruleId: "apar.r25",
        input: aparInput,
        params: aparCase.params,
        aparBinding: aparCase.aparBinding,
        screeningBinding: {},
      });
      const retained = await call({
        type: "run-retained",
        ruleId: "apar.r25",
        params: aparCase.params,
        aparBinding: aparCase.aparBinding,
        inputToken: registered.inputToken,
      });
      const results = [
        {
          id: "full-apar-foreign-screening-binding-invalidates-token",
          pass:
            Boolean(failed.error) && retained.errorCode === "stale_apar_input",
          actual: {
            fullError: failed.error,
            retainedError: retained.error,
            retainedErrorCode: retained.errorCode,
            retainedReturnedResult: Boolean(retained.result),
          },
        },
      ];
      const sourceInput = {
        timestamps: new Float64Array(),
        timestampsUtc: request.input.timestamps.map((t) => t.value),
        equipmentIds: request.input.columns.equipment_id,
        columns: Object.fromEntries(
          Object.entries(request.input.columns)
            .filter(([n]) => n !== "equipment_id")
            .map(([n, v]) => [
              n,
              Float64Array.from(v, (x) => (x === null ? NaN : x)),
            ]),
        ),
      };
      for (const [name, params] of [
        ["false", false],
        ["zero", 0],
        ["empty-string", ""],
      ]) {
        const response = await call({
          type: "run",
          ruleId: request.ruleId,
          input: sourceInput,
          params,
          screeningBinding: request.screeningBinding,
        });
        results.push({
          id: "screening-falsy-root-params-" + name,
          pass: /invalid_parameter/.test(response.error || ""),
          actual: {
            error: response.error,
            returnedResult: Boolean(response.result),
          },
        });
      }
      worker.terminate();
      return results;
    },
    { workerUrl, request, aparCase, header, rows },
  );
  observations.push(...workerEvidence);
} finally {
  await browser.close();
}
const evidence = {
  phase,
  scope:
    "Actual copied maintained worker plus actual six-entry positive WASM catalog; no JS FDD logic",
  controls: observations,
};
await writeFile(output, JSON.stringify(evidence, null, 2) + "\n");
console.log(
  JSON.stringify({
    controls: observations.length,
    passed: observations.filter((x) => x.pass).length,
    phase,
  }),
);
if (phase === "after") assert.ok(observations.every((x) => x.pass));
