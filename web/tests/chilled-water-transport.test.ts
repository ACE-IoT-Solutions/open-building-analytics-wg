/** Executes the bridge's actual inline JS; this is not compiled WASM qualification. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { runInNewContext } from "node:vm";

const source = readFileSync(
  new URL(
    "../../packages/rust/crates/oba-wasm/src/chilled_water.rs",
    import.meta.url,
  ),
  "utf8",
);
const snippet = source.match(/inline_js = r#"([\s\S]*?)"#\)/)?.[1];
assert(snippet, "the real bridge inline JS must be present");
const transport = runInNewContext(
  `(() => { ${snippet.replaceAll("export function", "function")}
    return { copy: oba_chw1_copy_bytes, text: oba_chw1_well_formed };
  })()`,
) as {
  copy(value: unknown): Uint8Array | undefined;
  text(value: unknown): boolean;
};

test("CHW transport scans scalar text before any lossy UTF-16 conversion", () => {
  for (const value of [
    "",
    "\ufeff{}",
    "\u0000",
    "🚀",
    '"\\ud800"',
    "-0 5e-324",
  ])
    assert.equal(transport.text(value), true);
  for (const value of [
    "\ud800",
    "\udfff",
    "x\ud800",
    "\ud800x",
    "\ud800\ud800",
  ])
    assert.equal(transport.text(value), false);
  for (const value of [
    undefined,
    null,
    1,
    {},
    new String("{}"),
    new Uint8Array(),
  ])
    assert.equal(transport.text(value), false);
});

test("CHW transport copies precisely the view bytes without decoding or aliasing", () => {
  const backing = new Uint8Array([7, 0xff, 0, 0xc0, 0xaf, 8]);
  const view = backing.subarray(1, 5);
  const actual = transport.copy(view);
  assert(actual);
  assert.deepEqual(Array.from(actual), [0xff, 0, 0xc0, 0xaf]);
  view.fill(42);
  assert.deepEqual(Array.from(actual), [0xff, 0, 0xc0, 0xaf]);
  const foreign = runInNewContext("new Uint8Array([0, 255, 128])");
  assert.deepEqual(Array.from(transport.copy(foreign)!), [0, 255, 128]);
});

test("CHW transport never consults caller coercion, getters or proxy traps", () => {
  let accesses = 0;
  const poison = () => {
    accesses++;
    throw new Error("caller property accessed");
  };
  const spoof = Object.defineProperties(
    {},
    {
      [Symbol.toStringTag]: { get: poison },
      [Symbol.iterator]: { get: poison },
      length: { get: poison },
      toString: { get: poison },
    },
  );
  for (const value of [
    spoof,
    new Proxy({}, { get: poison }),
    new Proxy(new Uint8Array(), { get: poison }),
  ]) {
    assert.equal(transport.copy(value), undefined);
    assert.equal(transport.text(value), false);
  }
  const genuine = Object.defineProperties(new Uint8Array([1, 2]), {
    [Symbol.iterator]: { get: poison },
    length: { get: poison },
    constructor: { get: poison },
  });
  assert.deepEqual(Array.from(transport.copy(genuine)!), [1, 2]);
  assert.equal(accesses, 0);
});

test("CHW transport refuses other view kinds and detached input without throwing", () => {
  const detached = new Uint8Array([1, 2]);
  structuredClone(detached.buffer, { transfer: [detached.buffer] });
  for (const value of [
    detached,
    new Uint8ClampedArray(),
    new Int8Array(),
    new DataView(new ArrayBuffer(2)),
    new ArrayBuffer(2),
    [1, 2],
    "{}",
    null,
  ])
    assert.equal(transport.copy(value), undefined);
});
