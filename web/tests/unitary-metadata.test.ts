import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import { nativeProfiles } from "../src/lib/playground/profiles";
import type { Rule } from "../src/lib/generated/cards";
const root = resolve(import.meta.dirname, "../..");
const cards = ["g36.fcu", "g36.szvav"].flatMap((family) =>
  readdirSync(resolve(root, "rules", family)).map(
    (condition) =>
      JSON.parse(
        readFileSync(
          resolve(root, "rules", family, condition, "card.yaml"),
          "utf8",
        ),
      ) as Rule,
  ),
);

test("all 19 readable unitary cards stay unavailable to the native playground", () => {
  assert.equal(cards.length, 19);
  assert.deepEqual(nativeProfiles(cards), []);
  for (const card of cards)
    for (const capability of Object.values(card.implementations)) {
      assert.equal(capability.status, "not_implemented");
      assert.equal(capability.path, null);
    }
});

test("a commissioned allowance is not silently replaced with a numeric default", () => {
  const card = structuredClone(
    cards.find((card) => card.id === "g36.szvav.fc14")!,
  );
  card.implementations.rust.status = "implemented";
  assert.throws(() => nativeProfiles([card]), /commissioned numeric defaults/);
});
