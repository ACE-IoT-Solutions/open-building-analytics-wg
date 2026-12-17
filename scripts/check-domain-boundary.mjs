#!/usr/bin/env node
/** Guard the browser architecture: TS transports results; Rust/WASM produces rule outcomes.
 * Display geometry, unit conversion, parsing and presentation of outcomes remain permitted.
 * This static guard detects architectural violations; it is not a formal noninterference proof.
 */
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";
const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(resolve(root, "web/package.json"));
const ts = require("typescript");
const producer =
  /^(predicate|countTransitions|rollingRange|rollingMean|rollingStd|heldFor|cusum|runProof|confirmFault|evaluateRule|detectFault)$/i;
const outcomes = new Set([
  "raw",
  "confirmed",
  "faultSeconds",
  "coveredSeconds",
  "activeSeconds",
  "diagnostics",
  "fault_hours",
  "covered_hours",
  "active_hours",
  "fault_pct",
]);
const mutators = new Set([
  "set",
  "fill",
  "push",
  "splice",
  "copyWithin",
  "reverse",
  "sort",
]);
function property(node) {
  if (ts.isPropertyAccessExpression(node)) return node.name.text;
  if (
    ts.isElementAccessExpression(node) &&
    node.argumentExpression &&
    ts.isStringLiteral(node.argumentExpression)
  )
    return node.argumentExpression.text;
  return undefined;
}
function producesOutcome(node) {
  if (outcomes.has(property(node))) return true;
  if (ts.isElementAccessExpression(node) || ts.isPropertyAccessExpression(node))
    return producesOutcome(node.expression);
  return false;
}
export function inspectSource(source, filename) {
  const errors = [];
  const ast = ts.createSourceFile(
    filename,
    source,
    ts.ScriptTarget.Latest,
    true,
    ts.ScriptKind.TS,
  );
  const worker = filename
    .replaceAll("\\", "/")
    .match(
      /workers\/(engine|playground|aircx|economizer|vpacc|resetTrim|scheduleRuntime|unitaryFCU|unitarySZVAV|minimumOA|chilledWater)\.worker\.ts$/,
    );
  const report = (node, message) => {
    const { line } = ast.getLineAndCharacterOfPosition(node.getStart(ast));
    errors.push(`${filename}:${line + 1}: ${message}`);
  };
  function visit(node) {
    if (
      ts.isImportDeclaration(node) &&
      /(?:pkg\/|oba_wasm|\.wasm)/.test(node.moduleSpecifier.text) &&
      !worker
    )
      report(node, "Only declared native workers may import WASM bindings.");
    if (
      (ts.isFunctionDeclaration(node) ||
        ts.isVariableDeclaration(node) ||
        ts.isMethodDeclaration(node)) &&
      node.name &&
      producer.test(node.name.getText(ast))
    )
      report(
        node,
        "Rule predicates and temporal operators must remain in native implementations.",
      );
    if (
      ts.isPropertyAssignment(node) &&
      outcomes.has(node.name.getText(ast).replaceAll(/["']/g, "")) &&
      // Indexed native fields may cross the worker boundary unchanged for bounded views.
      !(
        worker &&
        ts.isElementAccessExpression(node.initializer) &&
        ts.isPropertyAccessExpression(node.initializer.expression) &&
        ["raw", "confirmed"].includes(node.initializer.expression.name.text) &&
        node.name.getText(ast).replaceAll(/["']/g, "") ===
          node.initializer.expression.name.text
      )
    )
      report(
        node,
        "TypeScript must consume, never fabricate rule output fields.",
      );
    if (
      ts.isBinaryExpression(node) &&
      node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment &&
      node.operatorToken.kind <= ts.SyntaxKind.LastAssignment &&
      producesOutcome(node.left)
    )
      report(
        node,
        "TypeScript must not mutate rule output arrays or summaries.",
      );
    if (ts.isCallExpression(node)) {
      const name = node.expression.getText(ast);
      if (
        name === "eval" ||
        name === "Function" ||
        name.startsWith("WebAssembly.")
      )
        report(node, "Dynamic evaluation bypasses the WASM worker boundary.");
      if (
        ts.isPropertyAccessExpression(node.expression) &&
        mutators.has(node.expression.name.text) &&
        producesOutcome(node.expression.expression)
      )
        report(node, "TypeScript must not overwrite rule output arrays.");
    }
    if (ts.isNewExpression(node) && node.expression.getText(ast) === "Function")
      report(node, "Dynamic functions bypass the WASM worker boundary.");
    ts.forEachChild(node, visit);
  }
  visit(ast);
  return errors;
}
function selfTest() {
  assert.equal(
    inspectSource(
      'import {run_chilled_water} from "../../pkg/oba_wasm"',
      "workers/chilledWater.worker.ts",
    ).length,
    0,
  );
  for (const path of [
    "components/ChilledWater.ts",
    "workers/chilledWater2.worker.ts",
  ])
    assert.ok(
      inspectSource(
        'import {run_chilled_water} from "../../pkg/oba_wasm"',
        path,
      ).length,
    );
  for (const field of [
    "fault_hours",
    "covered_hours",
    "active_hours",
    "fault_pct",
  ]) {
    assert.ok(
      inspectSource(`const forged = {${field}: value + 1}`, "lib/forged.ts")
        .length,
    );
    assert.ok(
      inspectSource(
        `output.aggregate.${field} = value`,
        "workers/chilledWater.worker.ts",
      ).length,
    );
  }
  assert.equal(
    inspectSource(
      'import {run_minimum_oa} from "../../pkg/oba_wasm"',
      "workers/minimumOA.worker.ts",
    ).length,
    0,
  );
  for (const path of [
    "components/MinimumOA.ts",
    "workers/minimumOA2.worker.ts",
  ])
    assert.ok(
      inspectSource('import {run_minimum_oa} from "../../pkg/oba_wasm"', path)
        .length,
    );
  assert.equal(
    inspectSource(
      'import {run_unitary_szvav} from "../../pkg/oba_wasm"',
      "workers/unitarySZVAV.worker.ts",
    ).length,
    0,
  );
  assert.ok(
    inspectSource(
      'import {run_unitary_szvav} from "../../pkg/oba_wasm"',
      "components/SZVAV.ts",
    ).length,
  );
  assert.equal(
    inspectSource(
      'import {run_schedule_runtime} from "../../pkg/oba_wasm"',
      "workers/scheduleRuntime.worker.ts",
    ).length,
    0,
  );
  assert.ok(
    inspectSource(
      'import {run_schedule_runtime} from "../../pkg/oba_wasm"',
      "components/ScheduleRuntime.ts",
    ).length,
  );

  assert.equal(
    inspectSource(
      'import {run_reset_trim} from "../../pkg/oba_wasm"',
      "workers/resetTrim.worker.ts",
    ).length,
    0,
  );
  assert.ok(
    inspectSource(
      'import {run_reset_trim} from "../../pkg/oba_wasm"',
      "components/ResetTrim.ts",
    ).length,
  );
  assert.equal(
    inspectSource(
      'import {run_vpacc} from "../../pkg/oba_wasm"',
      "workers/vpacc.worker.ts",
    ).length,
    0,
  );
  assert.ok(
    inspectSource(
      'import {run_vpacc} from "../../pkg/oba_wasm"',
      "components/Vpacc.ts",
    ).length,
  );
  assert.equal(
    inspectSource(
      "const point = {raw: output.raw[index], confirmed: output.confirmed[index]}",
      "workers/economizer.worker.ts",
    ).length,
    0,
  );
  assert.ok(
    inspectSource("const point = {raw: false}", "workers/economizer.worker.ts")
      .length,
  );
  assert.ok(
    inspectSource("const point = {raw: output.raw[index]}", "components/Bad.ts")
      .length,
  );

  assert.equal(
    inspectSource(
      'import {run_aircx} from "../../pkg/oba_wasm"',
      "workers/aircx.worker.ts",
    ).length,
    0,
  );
  assert.ok(
    inspectSource(
      'import {run_aircx} from "../../pkg/oba_wasm"',
      "components/Aircx.ts",
    ).length,
  );
  assert.ok(
    inspectSource(
      'import {run_aircx} from "../../pkg/oba_wasm"',
      "workers/unknown.worker.ts",
    ).length,
  );
  for (const source of [
    "function predicate(x) { return x > 1 }",
    "const rollingMean = xs => xs.reduce((a,b)=>a+b)",
    "const result = { raw: xs.map(x => x > 1) }",
    "result.confirmed[i] = true",
    "result.raw.fill(1)",
    'import {run} from "../../pkg/oba_wasm"',
    'new Function("return true")',
  ])
    assert.ok(inspectSource(source, "components/Bad.ts").length, source);
  for (const source of [
    "const x = Math.min(400, pixelX * zoom)",
    "const fahrenheit = celsius * 1.8 + 32",
    'const label = result.raw[i] < 0 ? "unknown" : Boolean(result.raw[i])',
    'import {run} from "../../pkg/oba_wasm"',
  ])
    assert.equal(
      inspectSource(source, "workers/engine.worker.ts").length,
      0,
      source,
    );
}
function scan(directory) {
  const errors = [];
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    if (["generated", "vendor"].includes(entry.name)) continue;
    const path = resolve(directory, entry.name);
    if (entry.isDirectory()) errors.push(...scan(path));
    else if (/\.(ts|vue)$/.test(entry.name)) {
      const text = readFileSync(path, "utf8");
      const source = entry.name.endsWith(".vue")
        ? [...text.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)]
            .map((match) => match[1])
            .join("\n")
        : text;
      errors.push(...inspectSource(source, relative(root, path)));
    }
  }
  return errors;
}
selfTest();
const errors = scan(resolve(root, "web/src"));
if (errors.length) {
  console.error(errors.join("\n"));
  process.exitCode = 1;
} else
  console.log(
    "Browser domain boundary passes (including rejection/display fixtures).",
  );
