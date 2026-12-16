import { test } from "node:test";
import assert from "node:assert/strict";
import { member, replace } from "../src/lib/resetTrim/json";
import { editParameter } from "../src/lib/economizer/parameters";
import {
  sourceSyntax,
  editOverride,
  effectiveRequest,
  type Overrides,
} from "../src/lib/resetTrim/overrides";

test("mixed control overrides exactly match sequential original edits without replacing source", () => {
  const history =
    '[{"equipment_id":"ﬃ👩‍🔬é","values":{"x":-0.0000,"y":1.2300e-300,"kind":true,"nested":[null,"\\\"},["]}}]';
  const source = ` {"history":${history}, "unknown":{"v":1.000e99}, "poll_seconds":3.000e2, "parameters":{"unknown":[true],"confirm_min":15.00}} `;
  const syntax = sourceSyntax(source);
  let old = source,
    overrides: Overrides = { values: {} };
  for (const [name, text] of [
    ["confirm_min", "0.125"],
    ["poll_seconds", "1.50e2"],
    ["confirm_min", "-0.00"],
    ["new_control", "2.30"],
  ]) {
    old =
      name === "poll_seconds"
        ? replace(
            old,
            name,
            member(editParameter('{"poll_seconds":0}', name, text), name),
          )
        : replace(
            old,
            "parameters",
            editParameter(member(old, "parameters"), name, text),
          );
    overrides = editOverride(syntax, overrides, name, text);
    const effective = effectiveRequest(source, overrides, syntax.spans);
    assert.equal(effective, old);
    assert.equal(member(effective, "history"), history);
    assert.equal(member(effective, "unknown"), '{"v":1.000e99}');
  }
  assert.equal(overrides.values.confirm_min, "-0.00");
  assert.equal(overrides.values.poll_seconds, "1.50e2");
  assert.equal(effectiveRequest(source, { values: {} }), source);
});

test("failed override edits are atomic and preserve raw admitted kinds", () => {
  const source =
    '{"parameters":{"confirm_min":5,"gate":[true]},"poll_seconds":300,"history":[]}';
  const syntax = sourceSyntax(source),
    original: Overrides = { values: {} };
  const valid = editOverride(syntax, original, "confirm_min", "-0.000");
  for (const invalid of ["", "true", "Infinity", '1,"history":[]']) {
    assert.throws(() => editOverride(syntax, valid, "confirm_min", invalid));
    assert.equal(valid.values.confirm_min, "-0.000");
  }
  assert.equal(
    member(effectiveRequest(source, valid, syntax.spans), "parameters"),
    '{"confirm_min":-0.000,"gate":[true]}',
  );
  assert.deepEqual(original, { values: {} });
  assert.throws(
    () =>
      effectiveRequest('{"parameters":{}}', {
        values: { poll_seconds: "1" },
        poll: "1",
      }),
    /Missing request member poll_seconds/,
  );
  assert.throws(
    () => sourceSyntax('{"parameters":{},"parameters":{}}'),
    /duplicate keys/,
  );
});

test("escaped member spelling and both replacement orders retain every untouched byte", () => {
  for (const source of [
    '{"poll_seconds":300,"para\\u006deters":{},"history":[]}',
    '{"para\\u006deters":{},"history":[],"poll_seconds":300}',
  ]) {
    const syntax = sourceSyntax(source);
    let overrides: Overrides = { values: {} };
    overrides = editOverride(syntax, overrides, "poll_seconds", "+3");
    overrides = editOverride(syntax, overrides, "confirm_min", "01");
    const result = effectiveRequest(source, overrides, syntax.spans);
    assert(result.includes('"para\\u006deters":{"confirm_min":1}'));
    assert(result.includes('"poll_seconds":3'));
    assert(result.includes('"history":[]'));
    assert.equal(overrides.values.poll_seconds, "3");
  }
});
