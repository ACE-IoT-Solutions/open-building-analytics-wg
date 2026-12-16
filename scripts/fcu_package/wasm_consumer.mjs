/** Literal request strings reach the extracted native strict parser unchanged. */
import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const [browser, input, output, variant] = process.argv.slice(2);
const api = await import(pathToFileURL(browser + "/oba_wasm.js"));
api.initSync({ module: fs.readFileSync(browser + "/oba_wasm_bg.wasm") });
const cases = JSON.parse(fs.readFileSync(input, "utf8"));
const rows =
  variant === "positive"
    ? cases.map((c) => ({
        id: c.id,
        raw: api.run_unitary_fcu(c.ruleId, c.request),
      }))
    : [];
let touched = 0;
const poison = new Proxy(
  {},
  {
    get() {
      touched++;
      throw new Error("payload touched");
    },
    ownKeys() {
      touched++;
      throw new Error("payload keys touched");
    },
  },
);
const guards = [];
for (let i = 1; i <= 5; i++) {
  const id = `g36.fcu.fc${String(i).padStart(2, "0")}`;
  const expected =
    variant === "actual-nim"
      ? "not_implemented"
      : variant === "negative-card" && i === 1
        ? "invalid_configuration"
        : undefined;
  if (expected) {
    const actual = JSON.parse(api.run_unitary_fcu(id, poison));
    assert.equal(actual.error.code, expected);
    assert.equal(
      actual.error.path,
      expected === "not_implemented" ? "/ruleId" : "/card",
    );
    guards.push({ id, code: expected, payloadUntouched: touched === 0 });
  }
}
const unknown = JSON.parse(api.run_unitary_fcu("g36.szvav.fc01", poison));
assert.equal(unknown.error.code, "unknown_rule");
assert.equal(unknown.error.path, "/ruleId");
guards.push({
  id: "g36.szvav.fc01",
  code: "unknown_rule",
  payloadUntouched: touched === 0,
});
if (variant === "positive") {
  for (const value of [null, undefined, 1, true, [], {}, poison]) {
    const actual = JSON.parse(api.run_unitary_fcu("g36.fcu.fc01", value));
    assert.equal(actual.error.code, "request_shape");
  }
  for (const id of ["g36.fcu.fc01", "g36.fcu.fc05"]) {
    assert.throws(() => api.run(id, poison, poison, poison), /batch_only/);
  }
}
assert.equal(touched, 0);
fs.writeFileSync(
  output,
  JSON.stringify({
    variant,
    rows,
    guards,
    payloadGetterCalls: touched,
    catalog: api.list_rules(),
  }) + "\n",
);
