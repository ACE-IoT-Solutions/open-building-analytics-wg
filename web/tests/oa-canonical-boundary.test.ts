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
    const profileId = "openfdd-chw-low-dt-postgres-16b34032-v1";
    const qualifiedPaths: Record<string, string> = {
      python:
        "packages/python/src/open_building_analytics/chilled_water/__init__.py",
      rust: "packages/rust/crates/oba-rules/src/chilled_water/mod.rs",
    };
    for (const [language, implementation] of Object.entries(
      chilledWater.implementations,
    )) {
      assert.equal(implementation.status, "not_implemented");
      assert.equal(implementation.path, null);
      assert.deepEqual(Object.keys(implementation.profiles ?? {}), [profileId]);
      const profile = implementation.profiles![profileId]!;
      assert.equal(
        profile.status,
        language in qualifiedPaths ? "implemented" : "not_implemented",
      );
      assert.equal(profile.path, qualifiedPaths[language] ?? null);
      assert.equal(profile.conformanceLevel, 1);
      assert.equal(
        profile.membershipManifest.sha256,
        "56d0625cc6448c98cac0935e96202590fa2ae25bc87a1521ce0e6e7ed9029440",
      );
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
