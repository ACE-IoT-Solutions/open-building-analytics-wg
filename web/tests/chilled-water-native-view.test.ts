/** Native output presentation mechanics; values come from literal independently frozen data. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
import type {
  Group,
  Snapshot,
  Window,
} from "../src/lib/chilled-water/protocol";
import { FIELDS } from "../src/lib/chilled-water/presentation";
test("all five exact fields and separate physical/null/empty source identities render as escaped text", async () => {
  const server = await createServer({
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const module = await server.ssrLoadModule(
      "/src/components/ChilledWaterNativeResult.vue",
    );
    const literal = JSON.parse(
      readFileSync(
        new URL(
          "../../rules/openfdd/chw-1/native-vectors/healthy/expected.json",
          import.meta.url,
        ),
        "utf8",
      ),
    );
    const original: Group = literal.groups[0];
    const group: Group = {
      ...original,
      equipmentId: '<physical & "qualified">',
      sourceEquipmentId: "",
      aggregate: { ...original.aggregate, equipment_id: null },
    };
    const snapshot: Snapshot = {
      token: "presentation-only",
      mode: "batch",
      total: 1,
    };
    const view: Window = { ...snapshot, start: 0, groups: [group] };
    const html = await renderToString(
      h(module.default, { snapshot, view, busy: false }),
    );
    for (const name of FIELDS) assert(html.includes(name), name);
    for (const name of FIELDS.filter((name) => name !== "equipment_id"))
      assert(html.includes(original.aggregate[name] ?? "NULL"));
    assert(html.includes("&lt;physical &amp;"));
    assert(!html.includes('<physical & "qualified">'));
    assert(html.includes("NULL"));
    assert(html.includes("&quot;&quot;"));
    assert(html.includes('tabindex="0"'));
    assert(html.includes('scope="col"'));
    assert(html.includes("Download complete native result"));
    const bound = await renderToString(
      h(module.default, {
        snapshot: {
          token: "empty-bound",
          mode: "bound",
          total: 0,
          equipmentId: "qualified",
        },
        view: {
          token: "empty-bound",
          mode: "bound",
          total: 0,
          equipmentId: "qualified",
          start: 0,
          groups: [],
        },
        busy: false,
      }),
    );
    assert(bound.includes("No source aggregate row"));
    assert(!bound.includes("zero source groups"));
    const empty = await renderToString(
      h(module.default, {
        snapshot: { token: "empty", mode: "batch", total: 0 },
        view: { token: "empty", mode: "batch", total: 0, start: 0, groups: [] },
        busy: false,
      }),
    );
    assert(empty.includes("zero source groups"));
    const refusal = await renderToString(
      h(module.default, {
        busy: false,
        refusal: {
          code: "source_execution_error",
          path: "",
          message: "<untrusted>",
          sqlState: "22003",
        },
      }),
    );
    for (const name of [
      "Profile",
      "Rule",
      "Code",
      "Path",
      "Message",
      "SQLSTATE",
      "22003",
      "&lt;untrusted&gt;",
    ])
      assert(refusal.includes(name), name);
    assert(!refusal.includes("<table"));
  } finally {
    await server.close();
  }
});
