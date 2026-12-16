import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const out = process.argv[2];
const cases = JSON.parse(fs.readFileSync(out + "/inputs.json"));
const c = cases.find(
  (c) =>
    c.ruleId === "g36.fcu.fc02" &&
    c.id.startsWith("native:") &&
    c.request.includes("own FCU"),
);
const results = [];
for (const variant of ["positive", "actual-nim", "negative-card"]) {
  const api = await import(
    pathToFileURL(out + "/" + variant + "/browser/oba_wasm.js")
  );
  api.initSync({
    module: fs.readFileSync(out + "/" + variant + "/browser/oba_wasm_bg.wasm"),
  });
  const descriptor = Object.getOwnPropertyDescriptor(
    String.prototype,
    "isWellFormed",
  );
  for (const mode of ["builtin", "fallback"]) {
    if (mode === "fallback")
      Object.defineProperty(String.prototype, "isWellFormed", {
        value: undefined,
        configurable: true,
      });
    try {
      for (const [name, text, bad] of [
        ["literal-high", String.fromCharCode(0xd800), true],
        ["literal-low", String.fromCharCode(0xdc00), true],
        ["escaped-high", "\\ud800", true],
        ["escaped-low", "\\udfff", true],
        ["paired-emoji", String.fromCodePoint(0x1f600), false],
        ["multibyte", "é温度", false],
      ]) {
        const actual = JSON.parse(
          api.run_unitary_fcu(c.ruleId, c.request.replace("own FCU", text)),
        );
        const expected =
          variant === "actual-nim"
            ? "not_implemented"
            : bad
              ? "request_shape"
              : undefined;
        if (expected) {
          assert.equal(actual.error.code, expected);
          assert.equal(
            actual.error.path,
            expected === "not_implemented" ? "/ruleId" : "",
          );
        } else {
          assert.deepEqual(
            actual,
            JSON.parse(api.run_unitary_fcu(c.ruleId, c.request)),
          );
        }
        results.push({
          variant,
          mode,
          name,
          code: actual.error?.code ?? "unchanged-native-response",
        });
      }
    } finally {
      if (descriptor)
        Object.defineProperty(String.prototype, "isWellFormed", descriptor);
      else delete String.prototype.isWellFormed;
    }
  }
}
fs.writeFileSync(
  out + "/bridge-edge-supplement.json",
  JSON.stringify({ count: results.length, results }, null, 2) + "\n",
);
console.log(
  "36 direct bridge edge controls passed, builtin and native-JS fallback",
);
