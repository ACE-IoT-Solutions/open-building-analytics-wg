import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { sampleStories } from "../src/lib/samples/catalog.ts";
import {
  displayNumber,
  displayUnit,
  heldPath,
  nearestSample,
  reading,
} from "../src/lib/samples/geometry.ts";
import {
  readPreference,
  resolvedTheme,
  savePreference,
  themeChoice,
} from "../src/lib/appearance.ts";

test("the pilot has exactly ten existing, distinct reference vectors with valid chart roles", () => {
  assert.equal(sampleStories.length, 10);
  assert.equal(new Set(sampleStories.map((s) => s.id)).size, 10);
  assert.equal(
    new Set(sampleStories.map((s) => s.ruleId + "/" + s.caseId)).size,
    10,
  );
  for (const story of sampleStories) {
    const rule = JSON.parse(
      readFileSync(
        new URL(
          `../src/data/generated/rule-${story.ruleId}.json`,
          import.meta.url,
        ),
        "utf8",
      ),
    );
    const vector = rule.vectors.find(
      (v: { case: { id: string } }) => v.case.id === story.caseId,
    );
    assert(vector?.input.length, story.id);
    if (story.initialSample !== undefined)
      assert(
        story.initialSample >= 0 && story.initialSample < vector.input.length,
      );
    for (const panel of story.panels)
      for (const series of panel.series)
        assert(
          rule.roles.required.some(
            (r: { name: string; unit: string }) =>
              r.name === series.role && r.unit === panel.unit,
          ),
          `${story.id}: ${series.role}`,
        );
  }
});
test("missing, nonfinite and blank readings are never converted to zero", () => {
  for (const value of [undefined, "", "  ", "NaN", "Infinity", "not a reading"])
    assert(Number.isNaN(reading(value)));
  assert.equal(reading("0"), 0);
  assert.equal(reading(" 22.5 "), 22.5);
});
test("held traces break at large gaps and do not extrapolate the final sample", () => {
  assert.equal(
    heldPath(
      [0, 3900, 3960],
      [10, 20, 30],
      3600,
      (x) => x,
      (y) => y,
    ),
    "M0,10 M3900,20 H3960 V30",
  );
});
test("a held observation ends at a missing sample, leaving the unknown interval empty", () => {
  assert.equal(
    heldPath(
      [0, 60, 120, 180],
      [10, NaN, 20, 21],
      3600,
      (x) => x,
      (y) => y,
    ),
    "M0,10 H60 M120,20 H180 V21",
  );
});
test("inspection selects by elapsed time rather than uniform sample spacing", () => {
  assert.equal(nearestSample([0, 60, 4000, 4060], 2000), 1);
  assert.equal(nearestSample([0, 60, 4000, 4060], 3980), 2);
});
test("display conversion changes coordinates and units without changing source values", () => {
  const source = [0, 100];
  assert.deepEqual(
    source.map((v) => displayNumber(v, "°C", true)),
    [32, 212],
  );
  assert.equal(displayNumber(249.08891, "Pa", true), 1);
  assert.equal(displayUnit("Pa", true), "in. w.g.");
  assert.deepEqual(source, [0, 100]);
});
test("system appearance follows the OS while explicit preferences take precedence", () => {
  assert.equal(themeChoice("invalid"), "system");
  assert.equal(resolvedTheme("system", false), "light");
  assert.equal(resolvedTheme("system", true), "dark");
  assert.equal(resolvedTheme("light", true), "light");
  assert.equal(resolvedTheme("dark", false), "dark");
});
test("blocked preference storage does not prevent session preferences", () => {
  const original = Object.getOwnPropertyDescriptor(globalThis, "localStorage");
  Object.defineProperty(globalThis, "localStorage", {
    configurable: true,
    get() {
      throw new Error("Storage unavailable");
    },
  });
  try {
    assert.equal(readPreference("oba-theme", "system"), "system");
    assert.doesNotThrow(() => savePreference("oba-theme", "light"));
  } finally {
    if (original) Object.defineProperty(globalThis, "localStorage", original);
    else Reflect.deleteProperty(globalThis, "localStorage");
  }
});
