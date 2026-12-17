/** Output presentation/ownership only; no request parsing or rule evaluation. */
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { PROFILE_ID, RULE_ID } from "../src/lib/chilled-water/protocol";
import { ChilledWaterResultStore } from "../src/lib/chilled-water/result-store";
import { envelope } from "../src/lib/chilled-water/response";

const aggregate = {
  equipment_id: "source",
  fault_hours: null,
  covered_hours: "0.00000000000000000000",
  active_hours: "123456789012345678901234567890.1200",
  fault_pct: "-0.00",
};
const bound = JSON.stringify({
  profileId: PROFILE_ID,
  equipmentId: "physical",
  aggregate,
});

test("all 66 frozen independent envelopes retain every exact output field", () => {
  const base = new URL(
    "../../rules/openfdd/chw-1/native-vectors/",
    import.meta.url,
  );
  const names = readdirSync(base);
  assert.equal(names.length, 66);
  for (const name of names) {
    const raw = readFileSync(new URL(`${name}/expected.json`, base), "utf8");
    assert.deepEqual(envelope(raw), JSON.parse(raw), name);
    const store = new ChilledWaterResultStore(name);
    const snapshot = store.retain("not parsed as a request", raw);
    assert.equal(store.export(snapshot.token).resultJson, raw);
    const window = store.window(snapshot.token, 0, 200);
    assert(window.groups.length <= 200);
    if ("groups" in envelope(raw)) {
      const expected = JSON.parse(raw).groups;
      assert.deepEqual(window.groups, expected);
    }
  }
});

test("bound source identity differs from physical identity without numeric coercion", () => {
  const store = new ChilledWaterResultStore("bound");
  const snapshot = store.retain('  {"n": -0, "n": 5e-324} \n', bound);
  assert.equal(snapshot.mode, "bound");
  const view = store.window(snapshot.token, 0, 200);
  assert.deepEqual(view.groups, [
    { equipmentId: "physical", sourceEquipmentId: "source", aggregate },
  ]);
  view.groups[0]!.aggregate.active_hours = "changed";
  assert.equal(
    store.window(snapshot.token, 0, 1).groups[0]!.aggregate.active_hours,
    aggregate.active_hours,
  );
  assert.equal(
    store.export(snapshot.token).request,
    '  {"n": -0, "n": 5e-324} \n',
  );
  assert.equal(store.export(snapshot.token).resultJson, bound);
});

test("batch pagination preserves all groups, null/empty/text-null identities and raw bytes", () => {
  const groups = Array.from({ length: 403 }, (_, index) => {
    const source = [null, "", "null"][index % 3]!;
    return {
      equipmentId: `physical-${index}`,
      sourceEquipmentId: source,
      aggregate: { ...aggregate, equipment_id: source },
    };
  });
  const raw = JSON.stringify({ profileId: PROFILE_ID, groups });
  const bytes = new Uint8Array([0xff, 0, 0xc0]);
  const store = new ChilledWaterResultStore("pages");
  const snapshot = store.retain(bytes, raw);
  bytes.fill(7);
  assert.equal(snapshot.total, 403);
  const actual = [0, 200, 400].flatMap(
    (start) => store.window(snapshot.token, start, 200).groups,
  );
  assert.deepEqual(actual, groups);
  assert.deepEqual(store.window(snapshot.token, 403, 200).groups, []);
  assert.deepEqual(store.window(snapshot.token, 0, 0).groups, []);
  const exported = store.export(snapshot.token);
  assert.deepEqual(Array.from(exported.request as Uint8Array), [0xff, 0, 0xc0]);
  (exported.request as Uint8Array).fill(9);
  assert.deepEqual(
    Array.from(store.export(snapshot.token).request as Uint8Array),
    [0xff, 0, 0xc0],
  );
  assert.equal(store.export(snapshot.token).resultJson, raw);
});

test("bound-null, empty batch and complete native refusal remain distinct", () => {
  const store = new ChilledWaterResultStore("empty");
  const rows = [
    [
      { profileId: PROFILE_ID, equipmentId: "physical", aggregate: null },
      "bound",
    ],
    [{ profileId: PROFILE_ID, groups: [] }, "batch"],
    [
      {
        profileId: PROFILE_ID,
        ruleId: RULE_ID,
        error: {
          code: "source_execution_error",
          path: "",
          message: "overflow",
          sqlState: "22003",
        },
      },
      "refusal",
    ],
  ] as const;
  for (const [value, mode] of rows) {
    const raw = JSON.stringify(value);
    const snapshot = store.retain("original", raw);
    assert.equal(snapshot.mode, mode);
    assert.equal(snapshot.total, 0);
    assert.deepEqual(store.window(snapshot.token, 0, 200).groups, []);
    assert.equal(store.export(snapshot.token).resultJson, raw);
  }
});

test("every bad/stale window or export invalidates the newer owner", () => {
  for (const [start, count] of [
    [-0, 1],
    [0, -0],
    [-1, 1],
    [0, 201],
    [0.1, 1],
    [0, NaN],
    [Infinity, 1],
    [0, Number.MAX_SAFE_INTEGER + 1],
  ]) {
    const store = new ChilledWaterResultStore("bad-window");
    const snapshot = store.retain("original", bound);
    assert.throws(
      () => store.window(snapshot.token, start!, count!),
      /at most 200/,
    );
    assert.throws(() => store.export(snapshot.token), /released/);
  }
  for (const operation of ["window", "export"] as const) {
    const store = new ChilledWaterResultStore(operation);
    const old = store.retain("A", bound);
    const current = store.retain("B", bound);
    assert.notEqual(old.token, current.token);
    assert.throws(
      () =>
        operation === "window"
          ? store.window(old.token, 0, 1)
          : store.export(old.token),
      /released/,
    );
    assert.throws(() => store.export(current.token), /released/);
  }
});

test("malformed native envelopes refuse atomically and release earlier results", () => {
  const value = JSON.parse(bound);
  const mutations = [
    { ...value, profileId: "foreign" },
    { ...value, extra: true },
    { ...value, aggregate: { ...aggregate, active_hours: null } },
    { ...value, aggregate: { ...aggregate, covered_hours: 1 } },
    { ...value, aggregate: { ...aggregate, fault_pct: "1\n" } },
    { ...value, aggregate: { ...aggregate, equipment_id: "\u0000" } },
    {
      profileId: PROFILE_ID,
      groups: [
        { equipmentId: "physical", sourceEquipmentId: "other", aggregate },
      ],
    },
    {
      profileId: PROFILE_ID,
      ruleId: RULE_ID,
      error: {
        code: "strict_json",
        path: "",
        message: "bad",
        sqlState: "22003",
      },
    },
    {
      profileId: PROFILE_ID,
      ruleId: RULE_ID,
      error: { code: "source_execution_error", path: "", message: "bad" },
    },
  ];
  for (const mutation of mutations) {
    const store = new ChilledWaterResultStore("malformed");
    const old = store.retain("first", bound);
    assert.throws(
      () => store.retain("second", JSON.stringify(mutation)),
      /Invalid native/,
    );
    assert.throws(() => store.export(old.token), /released/);
  }
});
