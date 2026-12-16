import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";

const cards = [1, 2, 3, 4, 5].map((n) =>
  JSON.parse(
    readFileSync(
      new URL(`../../rules/g36.fcu/fc0${n}/card.yaml`, import.meta.url),
      "utf8",
    ),
  ),
);

test("fan-coil anchors cover every declared required and conditional role", async () => {
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Component } = await server.ssrLoadModule(
      "/src/components/FanCoilSchematic.vue",
    );
    const union = new Set<string>();
    for (const card of cards) {
      const roles: string[] = [
        ...card.roles.required,
        ...card.roles.optional,
      ].map((r) => r.name);
      roles.forEach((role) => union.add(role));
      const html = await renderToString(
        h(Component, { roles, highlighted: roles[0] }),
      );
      const anchors = [
        ...html.matchAll(/<g([^>]*data-point-role="([^"]+)"[^>]*)>/g),
      ];
      assert.deepEqual(
        anchors.map((m) => m[2]).sort(),
        [...roles].sort(),
        card.id,
      );
      const description = html.match(/<desc[^>]*>([\s\S]*?)<\/desc>/)?.[1];
      assert.ok(description);
      for (const role of roles) assert.ok(description.includes(role));
      assert.equal(
        anchors.filter((m) => /point-highlighted/.test(m[1])).length,
        1,
      );
      assert.match(html, /Cooling, if installed/);
      assert.match(html, /Heating, if installed/);
      assert.match(html, /actual fan order and sensor stations/);
      assert.match(
        html,
        /cannot be inferred\s+from a room or zone temperature/,
      );
      assert.doesNotMatch(html, /schematic location not defined/);
    }
    assert.equal(union.size, 8);
    const together = await renderToString(
      h(
        "div",
        cards.map((card) =>
          h(Component, {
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
    const future = await renderToString(
      h(Component, { roles: ["future_fcu_point"] }),
    );
    assert.match(future, /Bindings without schematic anchors/);
    assert.match(future, /future_fcu_point/);
    assert.match(future, /schematic location not defined/);
  } finally {
    await server.close();
  }
});
