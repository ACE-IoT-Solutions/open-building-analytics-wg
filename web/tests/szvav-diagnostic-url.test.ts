import assert from "node:assert/strict";
import test from "node:test";
import { freshSZVAVWorkerAssetUrl } from "../browser/unitary-szvav-worker-url";
const base = "http://127.0.0.1:4330/assets/unitarySZVAV.worker-ab.js";
for (const suffix of [
  "",
  "?foo=a%20b&foo=a+b&x=%2f",
  "?malformed%ZZ=x#hash",
  "#?__oba_szvav_diagnostic=fragment",
  "?__oba_szvav_diagnostic_other=keep",
])
  test("ordinary asset/query bytes unchanged: " + suffix, () =>
    assert.equal(freshSZVAVWorkerAssetUrl(base + suffix), base + suffix),
  );
test("remove only actual instance query while preserving other bytes and fragment", () => {
  assert.equal(
    freshSZVAVWorkerAssetUrl(
      base + "?x=a%20b&__oba_szvav_diagnostic=old&x=a+b&raw=%2f#same",
    ),
    base + "?x=a%20b&x=a+b&raw=%2f#same",
  );
  assert.equal(
    freshSZVAVWorkerAssetUrl(base + "?__oba_szvav_diagnostic=old"),
    base,
  );
  assert.equal(
    freshSZVAVWorkerAssetUrl(base + "?__oba_szvav_diagnostic=old#same"),
    base + "#same",
  );
});
test("remove repeated/escaped exact key aliases, never unrelated keys or malformed fields", () => {
  assert.equal(
    freshSZVAVWorkerAssetUrl(
      base +
        "?%5f_oba_szvav_diagnostic=a&x=1&__oba_szvav_diagnostic=b&malformed%ZZ=z",
    ),
    base + "?x=1&malformed%ZZ=z",
  );
});
