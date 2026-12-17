/** Real source-intake aliases; no fabricated registered Rule or native evaluation. */
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
const intake = JSON.parse(
  readFileSync(
    new URL(
      "../../docs/evidence/cw3-measurement-context-20261217/bindings.json",
      import.meta.url,
    ),
    "utf8",
  ),
) as {
  registered: boolean;
  sourcePinSha256: string;
  bindings: {
    name: string;
    sourceRole: string;
    sourceUnit: string;
    siPreviewUnit: string;
    valueType: string;
  }[];
};
test("CW intake keeps water, external weather, fan and proof identities separate", async () => {
  assert.equal(intake.registered, false);
  const pin = readFileSync(
    new URL(
      "../../docs/evidence/cw3-source-intake-20261216/source-pins.json",
      import.meta.url,
    ),
  );
  assert.equal(
    createHash("sha256").update(pin).digest("hex"),
    intake.sourcePinSha256,
  );
  assert.equal(intake.bindings.length, 8);
  assert.equal(new Set(intake.bindings.map((b) => b.sourceRole)).size, 8);
  assert.ok(
    intake.bindings.every(
      (b) => b.valueType === "number" && b.name === `cw-intake.${b.sourceRole}`,
    ),
  );
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    cacheDir: "/tmp/oba-cw3-measurement-context-20261217/ssr-cache",
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Definition } = await server.ssrLoadModule(
      "/src/components/CoolingTowerDefinition.vue",
    );
    const { default: Diagram } = await server.ssrLoadModule(
      "/src/components/CoolingTowerSchematic.vue",
    );
    for (const rule of ["CW-APR-1", "CW-FAN-1", "CW-OPT-1"])
      for (const mode of ["sourceUnit", "siPreviewUnit"] as const) {
        const bindings = intake.bindings
          .filter(
            (b) =>
              rule !== "CW-OPT-1" ||
              b.sourceRole !== "cooling_tower_fan_command",
          )
          .map((b) => ({
            name: b.name,
            sourceRole: b.sourceRole,
            unit: b[mode],
          }));
        for (const b of bindings) {
          const html = await renderToString(
            h(Definition, {
              bindings,
              highlighted: b.name,
              unitContext: mode,
              textAlternative: "Station witness <not markup>",
            }),
          );
          assert.equal(
            [...html.matchAll(/data-point-role=/g)].length,
            bindings.length,
          );
          assert.equal([...html.matchAll(/point-highlighted/g)].length, 1);
          assert.match(html, /External weather-service context/);
          assert.match(html, /Unregistered source-intake/);
          assert.match(html, /Station witness &lt;not markup&gt;/);
          assert.match(html, new RegExp(`data-point-role="${b.name}"`));
          if (rule === "CW-OPT-1")
            assert.doesNotMatch(
              html,
              /data-source-role="cooling_tower_fan_command"/,
            );
        }
      }
    const html = await renderToString(
      h(Diagram, {
        bindings: [{ name: "unplaced", sourceRole: "unknown", unit: "1" }],
      }),
    );
    assert.match(html, /No schematic anchor: unplaced/);
  } finally {
    await server.close();
  }
});
