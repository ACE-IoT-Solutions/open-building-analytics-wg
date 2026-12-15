import assert from "node:assert/strict";
import test from "node:test";
import { computed, reactive } from "vue";
import { DisplayCoordinates } from "../src/lib/display-coordinates";

test("equal fresh clock buffers preserve only display values without aliasing caller data", () => {
  const cache = new DisplayCoordinates();
  const input = new Float64Array([0, 60, 120]);
  const original = cache.read(input);
  assert.deepEqual(original, [0, 60, 120]);
  assert.equal(cache.read(input.slice()), original);
  input[1] = 90;
  assert.deepEqual(original, [0, 60, 120]);
  assert.notEqual(cache.read(input), original);
  assert.deepEqual(cache.read(input), [0, 90, 120]);
});

test("every exact clock change invalidates display identity, including signed zero and length", () => {
  const cache = new DisplayCoordinates();
  let prior = cache.read(new Float64Array([0, 60]));
  for (const next of [[-0, 60], [-0, 60.00000000000001], [-0], [], [0, 60]]) {
    const actual = cache.read(new Float64Array(next));
    assert.notEqual(actual, prior);
    assert.deepEqual(actual, next);
    prior = actual;
  }
});

test("fresh native replies keep signal computation stable while changed clocks still recompute", () => {
  const props = reactive({ coordinates: new Float64Array([0, 60, 120]) });
  const cache = new DisplayCoordinates();
  const times = computed(() => cache.read(props.coordinates));
  let computations = 0;
  const signal = computed(() => {
    computations++;
    return times.value.join(",");
  });
  assert.equal(signal.value, "0,60,120");
  for (let update = 0; update < 20; update++) {
    props.coordinates = props.coordinates.slice();
    assert.equal(signal.value, "0,60,120");
  }
  assert.equal(computations, 1);
  props.coordinates = new Float64Array([0, 60, 180]);
  assert.equal(signal.value, "0,60,180");
  assert.equal(computations, 2);
});
