/** Uses the actual unregistered proposal, never a fabricated registered Rule. */
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
const directory = new URL(
  "../../docs/evidence/chw1-public-contract-proposal-20261216/",
  import.meta.url,
);
const bytes = readFileSync(new URL("roles-proposed.json", directory));
const freeze = JSON.parse(
  readFileSync(new URL("_generated/freeze.json", directory), "utf8"),
);
assert.equal(
  createHash("sha256").update(bytes).digest("hex"),
  freeze.files.find(
    (row: { path: string }) => row.path === "roles-proposed.json",
  ).sha256,
);
const original = JSON.parse(bytes.toString());
const proposal = JSON.parse(
  readFileSync(
    new URL(
      "../../docs/evidence/chw1-public-facade-development-20261216/roles-amended.json",
      import.meta.url,
    ),
    "utf8",
  ),
) as {
  unregistered: boolean;
  roles: {
    sourceRole: string;
    canonicalRole: string;
    canonicalUnit: string;
    sourceUnit: string;
    valueType: string;
  }[];
};
test("proposal diagram preserves nine real roles, two station meanings and seven separate numeric evidence bindings", async () => {
  assert.equal(proposal.unregistered, true);
  const amended = structuredClone(original);
  const command = amended.roles.find(
    (role: { canonicalRole: string }) =>
      role.canonicalRole === "chilled_water_pump_command",
  );
  assert.ok(command);
  command.canonicalRole = "chilled_water_screening_pump_command";
  const concepts = (roles: typeof proposal.roles) =>
    roles.map(
      ({
        sourceRole,
        canonicalRole,
        sourceUnit,
        canonicalUnit,
        valueType,
      }) => ({
        sourceRole,
        canonicalRole,
        sourceUnit,
        canonicalUnit,
        valueType,
      }),
    );
  assert.deepEqual(concepts(proposal.roles), concepts(amended.roles));

  assert.equal(proposal.roles.length, 9);
  assert.equal(
    new Set(proposal.roles.map((role) => role.canonicalRole)).size,
    9,
  );
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    cacheDir:
      (process.env.CHW_PROOF || "/tmp/oba-w4-chilled-water-static-20261216") +
      "/vite-cache",
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Definition } = await server.ssrLoadModule(
      "/src/components/ChilledWaterDefinition.vue",
    );
    const { default: Diagram } = await server.ssrLoadModule(
      "/src/components/ChilledWaterSchematic.vue",
    );
    const roles = proposal.roles.map((role) => role.canonicalRole);
    for (const mode of ["sourceUnit", "canonicalUnit"] as const) {
      const html = await renderToString(
        h(Definition, {
          roles: proposal.roles.map((role) => ({
            name: role.canonicalRole,
            unit: role[mode],
          })),
          highlighted: roles[2],
          unitContext: mode,
          textAlternative: "Explicit fixture station witness <not markup>",
        }),
      );
      const anchors = [
        ...html.matchAll(/<g([^>]*data-point-role="([^"]+)"[^>]*)>/g),
      ];
      assert.deepEqual(
        anchors.map((match) => match[2]).sort(),
        [...roles].sort(),
      );
      assert.equal(
        anchors.filter((match) => match[1].includes("temperature-station"))
          .length,
        2,
      );
      assert.equal(
        anchors.filter((match) => match[1].includes("logical-evidence")).length,
        7,
      );
      assert.equal(
        anchors.filter((match) => match[1].includes("point-highlighted"))
          .length,
        1,
      );
      assert.equal([...html.matchAll(/data-role=/g)].length, 9);
      for (const role of proposal.roles) {
        const row = [...html.matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/g)].find(
          (match) => match[1].includes(`data-role="${role.canonicalRole}"`),
        );
        assert.equal(
          row?.[1].match(/<td[^>]*>([^<]*)<\/td>/)?.[1],
          role[mode],
          role.canonicalRole,
        );
      }
      assert.match(html, /not registered or a live rule capability/);
      assert.match(html, /Numeric indicator · not Boolean/);
      assert.match(html, /Numeric command · not percent/);
      assert.match(
        html,
        /No pump order, chiller-port or served-load topology is inferred/,
      );
      assert.match(html, /Explicit fixture station witness &lt;not markup&gt;/);
      const description =
        html.match(/<desc[^>]*>([\s\S]*?)<\/desc>/)?.[1] || "";
      for (const role of roles) assert.ok(description.includes(role), role);
    }
    const together = await renderToString(
      h("div", [h(Diagram, { roles }), h(Diagram, { roles })]),
    );
    const ids = [...together.matchAll(/\bid="([^"]+)"/g)].map(
      (match) => match[1],
    );
    assert.equal(ids.length, new Set(ids).size);
    for (const match of together.matchAll(
      /aria-(?:labelledby|describedby)="([^"]+)"/g,
    ))
      for (const id of match[1].split(" ")) assert(ids.includes(id));
    const unknown = await renderToString(
      h(Diagram, { roles: ["future_chilled_water_binding"] }),
    );
    assert.match(unknown, /Bindings without schematic anchors/);
    assert.match(unknown, /future_chilled_water_binding/);
    assert.doesNotMatch(unknown, /data-point-role=/);
    const empty = await renderToString(h(Diagram, { roles: [] }));
    assert.doesNotMatch(empty, /data-point-role=/);
  } finally {
    await server.close();
  }
});

test("registered CHW card routes all nine real bindings to water context", async () => {
  const card = JSON.parse(
    readFileSync(
      new URL("../../rules/openfdd/chw-1/card.yaml", import.meta.url),
      "utf8",
    ),
  );
  assert.equal(card.id, "openfdd.chw-1");
  assert.equal(card.specVersion, "0.6.0");
  const roles = [...card.roles.required, ...card.roles.optional];
  assert.equal(roles.length, 9);
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: false },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Context } = await server.ssrLoadModule(
      "/src/components/RuleMeasurementContext.vue",
    );
    for (const role of roles) {
      const html = await renderToString(
        h(Context, { rule: card, highlighted: role.name }),
      );
      assert.match(html, /Chilled-water measurement context/);
      assert.doesNotMatch(
        html,
        /ahu-schematic|Unregistered chilled-water|Highlighted proposed binding/,
      );
      assert.equal([...html.matchAll(/data-point-role="/g)].length, 9);
      assert.equal(
        [
          ...html.matchAll(
            /data-point-role="[^"]+"[^>]*point-highlighted|point-highlighted[^>]*data-point-role="[^"]+"/g,
          ),
        ].length,
        1,
      );
      assert.ok(html.includes(`data-point-role="${role.name}"`));
      assert.match(html, new RegExp(`id="chilled-water-[^" ]+-${role.name}"`));
      assert.ok(html.includes(`Highlighted binding: ${role.name}`));
    }
  } finally {
    await server.close();
  }
});
