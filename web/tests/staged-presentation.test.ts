import { test } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
import katex from "katex";

test("eligibility has its own equation, qualified graph and unassessed explanation", async () => {
  const server = await createServer({
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Component } = await server.ssrLoadModule(
      "/src/components/InputEligibility.vue",
    );
    const mathHtml = katex.renderToString(String.raw`|\bar R-\bar O|\ge6`, {
      throwOnError: true,
      trust: false,
    });
    const html = await renderToString(
      h(Component, {
        mathHtml,
        graph: {
          nodes: [
            { id: "current", label: "return_air_temperature [current]" },
            { id: "processed", label: "return_air_temperature [processed]" },
            { id: "compare", label: "gte" },
          ],
          edges: [{ from: "processed", to: "compare" }],
        },
      }),
    );
    assert.match(html, /Input eligibility<\/h3>/);
    assert.match(
      html,
      /False or unknown eligibility means unassessed, rather than healthy/,
    );
    assert.match(html, /Confirmation resets/);
    assert.match(html, /fan activation and active time remain intact/);
    assert.match(html, /Commissioning test mode cannot bypass/);
    assert.match(html, /class="katex"/);
    assert.match(
      html,
      /Input eligibility graph; only true permits fault assessment/,
    );
    assert.doesNotMatch(html, /raw predicate/);
    assert.match(html, /return_air_temperature \[current\]/);
    assert.match(html, /return_air_temperature \[processed\]/);
  } finally {
    await server.close();
  }
});
