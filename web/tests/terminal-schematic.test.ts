import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";

const cards = ["airflow", "zone-temperature", "reheat-differential"].map((id) =>
  JSON.parse(
    readFileSync(
      new URL(`../../rules/vpacc/${id}/card.yaml`, import.meta.url),
      "utf8",
    ),
  ),
);

test("each actual terminal channel renders all its role anchors and a matching text alternative", async () => {
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Component } = await server.ssrLoadModule(
      "/src/components/TerminalSchematic.vue",
    );
    for (const card of cards) {
      const roles: string[] = card.roles.required.map(
        (role: { name: string }) => role.name,
      );
      const html = await renderToString(
        h(Component, { roles, highlighted: roles[0] }),
      );
      const anchors = [
        ...html.matchAll(/<g([^>]*data-point-role="([^"]+)"[^>]*)>/g),
      ];
      assert.deepEqual(
        anchors.map((match) => match[2]).sort(),
        [...roles].sort(),
        card.id,
      );
      const description = html.match(/<desc[^>]*>([\s\S]*?)<\/desc>/)?.[1];
      assert.ok(description);
      for (const role of roles)
        assert.ok(description.includes(role), `${card.id}/${role}`);
      assert.match(
        anchors.find((match) => match[2] === roles[0])![1],
        /class="point-highlighted"/,
      );
      assert.equal(
        anchors.filter((match) => /class="point-highlighted"/.test(match[1]))
          .length,
        1,
      );
      assert.match(
        html,
        /role="region"[^>]*aria-label="Terminal diagram viewer"/,
      );
      assert.match(html, /tabindex="0"/);
      assert.match(html, /left and right arrow keys/);
      assert.doesNotMatch(html, /schematic location not defined/);
      const references = anchors.filter((match) =>
        /data-binding-kind="reference"/.test(match[1]),
      );
      assert.equal(
        references.length,
        card.id === "vpacc.reheat-differential" ? 2 : 0,
      );
      assert.match(html, /do not assert exact coil ports/);
      assert.match(
        html,
        /Controller targets and occupied truth are supplied evidence/,
      );
    }

    const together = await renderToString(
      h(
        "div",
        cards.map((card) =>
          h(Component, {
            roles: card.roles.required.map(
              (role: { name: string }) => role.name,
            ),
          }),
        ),
      ),
    );
    const ids = [...together.matchAll(/\bid="([^"]+)"/g)].map(
      (match) => match[1],
    );
    assert.equal(
      ids.length,
      new Set(ids).size,
      "multiple diagrams must not share SVG IDs",
    );
    for (const match of together.matchAll(
      /aria-(?:labelledby|describedby)="([^"]+)"/g,
    ))
      for (const id of match[1].split(" "))
        assert.ok(ids.includes(id), `missing ${id}`);
    for (const match of together.matchAll(/marker-end="url\(#([^)]+)\)"/g))
      assert.ok(ids.includes(match[1]), `missing flow marker ${match[1]}`);

    const future = await renderToString(
      h(Component, { roles: ["unmapped_future_role"] }),
    );
    assert.match(future, /Bindings without schematic anchors/);
    assert.match(future, /unmapped_future_role/);
    assert.match(future, /schematic location not defined/);
  } finally {
    await server.close();
  }
});
