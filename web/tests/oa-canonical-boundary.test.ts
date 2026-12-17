import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { createServer } from "vite";
import type { Rule } from "../src/lib/content";

test("real aggregate OA and CHW metadata cannot enter the canonical rule branch", async () => {
  const server = await createServer({
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { isCanonicalRule } = await server.ssrLoadModule(
      "/src/lib/content.ts",
    );
    const load = (path: string): Rule =>
      JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
    const aggregate = load("../../rules/openfdd/oa-1/card.yaml");
    const chilledWater = load("../../rules/openfdd/chw-1/card.yaml");
    assert.ok("chilledWaterLowDelta" in chilledWater.pipeline);
    assert.equal(isCanonicalRule(chilledWater), false);
    assert.equal(chilledWater.outputs.kind, "exact-source-aggregate");
    for (const implementation of Object.values(chilledWater.implementations)) {
      assert.equal(implementation.status, "not_implemented");
      assert.equal(implementation.path, null);
      for (const profile of Object.values(implementation.profiles ?? {})) {
        assert.equal(profile.status, "not_implemented");
        assert.equal(profile.conformanceLevel, 1);
      }
    }
    const canonical = load("../../rules/g36.mzvav/fc01/card.yaml");
    assert.ok("minimumOutdoorAir" in aggregate.pipeline);
    assert.equal(aggregate.logic.kind, "procedural");
    assert.equal(isCanonicalRule(aggregate), false);
    assert.equal(isCanonicalRule(canonical), true);
    for (const implementation of Object.values(aggregate.implementations)) {
      assert.equal(implementation.status, "not_implemented");
      assert.equal(implementation.path, null);
    }
  } finally {
    await server.close();
  }
});
