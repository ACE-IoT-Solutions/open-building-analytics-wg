import assert from "node:assert/strict";
import { test } from "node:test";
import { AparTransportCache } from "../src/workers/apar-transport-cache";
import type { AparBinding, RuleInput } from "../src/lib/runtime";

function fixture() {
  let creates = 0;
  let frees = 0;
  let conversions = 0;
  let fail = false;
  const calls: unknown[][] = [];
  const cache = new AparTransportCache(
    () => {
      if (fail) throw new Error("prepare failed");
      creates++;
      return {
        run: (...args) => {
          calls.push(args);
          return args;
        },
        free: () => {
          frees++;
        },
      };
    },
    (tokens) => {
      conversions++;
      if (tokens.some((token) => token.endsWith("100Z")))
        throw new Error("invalid nanosecond link");
      return new Float64Array([0, 60]);
    },
  );
  const input: RuleInput = {
    timestamps: new Float64Array([0, 60]),
    columns: { temperature: new Float64Array([NaN, 0]) },
    equipmentIds: ["01", "01"],
  };
  return {
    cache,
    input,
    calls,
    counts: () => [creates, frees, conversions],
    fail: (value: boolean) => {
      fail = value;
    },
  };
}

test("reuse forwards every current rule, parameter and binding", () => {
  const f = fixture();
  const params = { threshold: 2 };
  const binding = {} as AparBinding;
  f.cache.run("first", f.input, {}, undefined);
  f.cache.run("second", f.input, params, binding);
  assert.deepEqual(f.counts(), [1, 0, 0]);
  assert.equal(f.calls[1]![0], "second");
  assert.equal(f.calls[1]![1], params);
  assert.equal(f.calls[1]![2], binding);
});

test("UTC cache compares original tokens and rejects sparse arrays", () => {
  const f = fixture();
  f.input.timestampsUtc = ["a", "b"];
  f.cache.run("id", f.input, {});
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [1, 0, 1]);
  f.input.timestampsUtc[1] = "different-but-same-projection";
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [1, 0, 2]);
  f.input.timestampsUtc[1] = "2026-01-01T00:01:00.000000100Z";
  assert.throws(() => f.cache.run("id", f.input, {}), /nanosecond/);
  assert.deepEqual(f.counts(), [1, 0, 3]);
  f.input.timestampsUtc = new Array<string>(2);
  assert.throws(() => f.cache.run("id", f.input, {}), /string array/);
});

test("snapshots detect mutated values, keys, clocks and equipment labels", () => {
  const f = fixture();
  f.cache.run("id", f.input, {});
  f.input.columns.temperature![1] = 1;
  f.cache.run("id", f.input, {});
  f.input.timestamps[1] = 120;
  f.cache.run("id", f.input, {});
  f.input.equipmentIds![0] = "1";
  f.cache.run("id", f.input, {});
  f.input.columns.extra = new Float64Array([1, 1]);
  f.cache.run("id", f.input, {});
  delete f.input.columns.extra;
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [6, 5, 0]);
});

test("NaN compares equal but signed zero invalidates prepared input", () => {
  const f = fixture();
  f.cache.run("id", f.input, {});
  f.input.columns.temperature = new Float64Array([NaN, 0]);
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [1, 0, 0]);
  f.input.columns.temperature[1] = -0;
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [2, 1, 0]);
});

test("invalid containers never borrow a prepared batch", () => {
  const f = fixture();
  f.cache.run("id", f.input, {});
  for (const invalid of [new Float32Array([0, 60]), [0, 60], [false, 60]]) {
    assert.throws(
      () =>
        f.cache.run(
          "id",
          { ...f.input, timestamps: invalid } as unknown as RuleInput,
          {},
        ),
      /Float64Array/,
    );
    assert.throws(
      () =>
        f.cache.run(
          "id",
          {
            ...f.input,
            columns: { temperature: invalid },
          } as unknown as RuleInput,
          {},
        ),
      /Float64Array/,
    );
  }
  for (const equipmentIds of [["01", 1], new Array(2), "01"])
    assert.throws(
      () =>
        f.cache.run(
          "id",
          { ...f.input, equipmentIds } as unknown as RuleInput,
          {},
        ),
      /string array/,
    );
  assert.equal(f.calls.length, 1);
  assert.deepEqual(f.counts(), [1, 0, 0]);
});

test("failed preparation preserves old handle until successful replacement", () => {
  const f = fixture();
  f.cache.run("id", f.input, {});
  f.input.timestamps[1] = 120;
  f.fail(true);
  assert.throws(() => f.cache.run("id", f.input, {}), /prepare failed/);
  assert.deepEqual(f.counts(), [1, 0, 0]);
  f.input.timestamps[1] = 60;
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [1, 0, 0]);
  f.fail(false);
  f.input.timestamps[1] = 120;
  f.cache.run("id", f.input, {});
  assert.deepEqual(f.counts(), [2, 1, 0]);
});
