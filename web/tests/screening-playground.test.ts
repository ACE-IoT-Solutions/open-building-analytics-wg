import { test } from "node:test";
import assert from "node:assert/strict";
import {
  screeningBinding,
  mappedScreeningRole,
} from "../src/lib/playground/screening";
const job = { id: "explicit", ruleId: "openfdd.ahu-ducthi", params: {} };
test("binding transport preserves qualified identity and does not infer optional operands", () => {
  const binding = screeningBinding({
    ...job,
    screeningBindingText: JSON.stringify({
      equipmentId: "01",
      sourceRoleColumns: {
        discharge_air_static_pressure: "discharge_air_static_pressure",
      },
      resolvedProofProvenance: "Explicit qualified proof only",
    }),
  });
  assert.equal(binding.equipmentId, "01");
  assert.equal(
    mappedScreeningRole(binding, "discharge_air_static_pressure"),
    true,
  );
  assert.equal(
    mappedScreeningRole(binding, "supply_fan_operating_status"),
    false,
  );
  assert.equal(mappedScreeningRole(binding, "constructor"), false);
});
test("malformed JSON has an explicit transport error; parsed contract validation remains native", () => {
  assert.throws(
    () => screeningBinding({ ...job, screeningBindingText: "{" }),
    /invalid_binding/,
  );
  assert.equal(
    screeningBinding({ ...job, screeningBindingText: "null" }),
    null,
  );
});
