import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
const names = [
  "high-loop-pressure",
  "high-supply-water-temperature",
  "low-water-delta-t",
  "no-loop-pressure-target-reset",
  "no-supply-water-target-reset",
];
const cards = names.map((name) =>
  JSON.parse(
    readFileSync(
      new URL(
        `../src/data/generated/rule-aircx.hw.${name}.json`,
        import.meta.url,
      ),
      "utf8",
    ),
  ),
);
test("five real hot-water pages expose every fixed cohort and supplied target", async () => {
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Context } = await server.ssrLoadModule(
      "/src/components/RuleMeasurementContext.vue",
    );
    const { default: Diagram } = await server.ssrLoadModule(
      "/src/components/HotWaterSchematic.vue",
    );
    const union = new Set<string>();
    for (const card of cards) {
      const roles: string[] = [
        ...card.roles.required,
        ...card.roles.optional,
      ].map((r) => r.name);
      roles.forEach((role) => union.add(role));
      const html = await renderToString(
        h(Context, { rule: card, highlighted: roles[0] }),
      );
      const anchors = [
        ...html.matchAll(/<g([^>]*data-point-role="([^"]+)"[^>]*)>/g),
      ];
      assert.deepEqual(
        anchors.map((m) => m[2]).sort(),
        [...roles].sort(),
        card.id,
      );
      assert.equal(
        anchors.filter((m) => /point-highlighted/.test(m[1])).length,
        1,
      );
      assert.equal([...html.matchAll(/data-role=/g)].length, roles.length);
      assert.equal([...html.matchAll(/\(when supplied\)/g)].length, 2);
      assert.match(html, /not a member count or one physical sensor/);
      assert.match(html, /missing members never shrink the denominator/);
      assert.match(html, /Targets participate only when explicitly supplied/);
      assert.match(html, /percent unit/);
      assert.doesNotMatch(
        html,
        /when installed|Declared canonical SI roles|schematic location not defined/,
      );
      const desc = html.match(/<desc[^>]*>([\s\S]*?)<\/desc>/)?.[1] || "";
      for (const role of roles) assert.ok(desc.includes(role), role);
    }
    assert.equal(union.size, 8);
    const together = await renderToString(
      h(
        "div",
        cards.map((card) =>
          h(Diagram, {
            roles: [...card.roles.required, ...card.roles.optional].map(
              (r) => r.name,
            ),
          }),
        ),
      ),
    );
    const ids = [...together.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]);
    assert.equal(ids.length, new Set(ids).size);
    for (const match of together.matchAll(
      /aria-(?:labelledby|describedby)="([^"]+)"/g,
    ))
      for (const id of match[1].split(" ")) assert.ok(ids.includes(id));
    assert.match(
      await renderToString(h(Diagram, { roles: ["future_water_binding"] })),
      /future_water_binding/,
    );
    const air = JSON.parse(
      readFileSync(
        new URL(
          "../src/data/generated/rule-aircx.air.high-sat.json",
          import.meta.url,
        ),
        "utf8",
      ),
    );
    assert.doesNotMatch(
      await renderToString(h(Context, { rule: air, highlighted: "" })),
      /Hot-water diagram viewer/,
    );
  } finally {
    await server.close();
  }
});
