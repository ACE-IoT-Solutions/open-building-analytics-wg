import assert from "node:assert/strict";
import { test } from "node:test";
import { Utf8InputBuffer } from "../src/lib/resetTrim/utf8";

test("owned encoder preserves Unicode, escaped text and lone UTF-16 byte semantics", () => {
  const input = new Utf8InputBuffer();
  const oracle = new TextEncoder();
  for (const text of [
    "",
    "ASCII",
    "é中😀",
    "\ud800",
    "\udfff",
    "\\ud800",
    '"\\\""',
    "private".repeat(10000),
    "short",
    "😀".repeat(20000),
  ]) {
    assert.deepEqual(input.encode(text), oracle.encode(text));
  }
  input.clear();
});

test("Clear and growth zero old owned views and release them from later calls", () => {
  const input = new Utf8InputBuffer();
  const first = input.encode("private");
  input.encode("larger request".repeat(100));
  assert.ok(first.every((value) => value === 0));
  const current = input.encode("retained");
  input.clear();
  assert.ok(current.every((value) => value === 0));
  assert.equal(new TextDecoder().decode(input.encode("fresh")), "fresh");
  assert.ok(current.every((value) => value === 0));
});

test("encoding failure zeroes the previous caller bytes before another request", () => {
  const input = new Utf8InputBuffer();
  const old = input.encode("private");
  assert.throws(() => input.encode(null as unknown as string));
  assert.ok(old.every((value) => value === 0));
  assert.equal(new TextDecoder().decode(input.encode("next")), "next");
});
