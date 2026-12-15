import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { member, replace } from "../src/lib/resetTrim/json";
import { editParameter } from "../src/lib/economizer/parameters";
test("RESET/TRIM control edits retain raw history lexemes, JSON kinds and unrelated parameter order", () => {
  const history =
    '[{"equipment_id":"01","timestamp_utc":"0001-01-01T00:00:00.000001Z","values":{"discharge_air_temperature":true,"x":-0.0000,"y":1.2300e-300,"z":["0",null]}}]';
  const original = `{"profile_id":"p","poll_seconds":300.0,"parameters":{"require_operational_gate":[true],"confirm_min":15.00},"history":${history}}`;
  const next = replace(
    original,
    "parameters",
    editParameter(member(original, "parameters"), "confirm_min", "0.125"),
  );
  assert.equal(member(next, "history"), history);
  assert.equal(member(next, "poll_seconds"), "300.0");
  assert.equal(
    member(next, "parameters"),
    '{"require_operational_gate":[true],"confirm_min":0.125}',
  );
  assert.throws(() => replace(original, "parameters", '{},"history":[]'));
  assert.throws(() => member('{"x":1,"x":2}', "x"));
});
test("all70 portal composites retain original bytes and exact request/expected slices without fake CSV", () => {
  let count = 0;
  for (const id of ["reset-1", "trim-1"]) {
    const card = JSON.parse(
      readFileSync(
        new URL(
          `../src/data/generated/rule-openfdd.${id}.json`,
          import.meta.url,
        ),
        "utf8",
      ),
    );
    assert.deepEqual(card.vectors, []);
    assert.equal(card.resetTrimFigures.length, 3);
    for (const vector of card.resetTrimVectors) {
      const path = new URL(
        `../../rules/openfdd/${id}/vectors/${vector.case.case_id}/case.json`,
        import.meta.url,
      );
      const raw = readFileSync(path, "utf8");
      assert.equal(vector.caseJson, raw);
      assert.deepEqual(vector.case, JSON.parse(raw));
      assert.ok(raw.includes(vector.requestJson));
      assert.ok(raw.includes(vector.expectedJson));
      assert.deepEqual(JSON.parse(vector.expectedJson), vector.case.expected);
      assert.equal(
        readFileSync(
          new URL(
            `../public/vectors/openfdd.${id}/${vector.case.case_id}/case.json`,
            import.meta.url,
          ),
          "utf8",
        ),
        raw,
      );
      count++;
    }
  }
  assert.equal(count, 70);
});
test("raw member scanning preserves nested punctuation and escaped strings in any member order", () => {
  const history = JSON.stringify([
    {
      values: {
        label: '\\"}, [ \"parameters\":',
        nested: [null, {}, [true, '\\\\"']],
      },
    },
  ]);
  const parameters = JSON.stringify({
    label: '} , [ "',
    nested: [{}, [null, true]],
  });
  const request = `{"history":${history},"poll_seconds":3.000e2,"parameters":${parameters}}`;
  assert.equal(member(request, "history"), history);
  assert.equal(member(request, "parameters"), parameters);
  const edited = replace(request, "parameters", '{"confirm_min":-0.00}');
  assert.equal(member(edited, "history"), history);
  assert.equal(member(edited, "poll_seconds"), "3.000e2");
  assert.equal(member(edited, "parameters"), '{"confirm_min":-0.00}');
});
