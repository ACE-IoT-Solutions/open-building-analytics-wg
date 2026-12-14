import { test } from "node:test";
import { createServer as createHttpServer } from "node:http";
import assert from "node:assert/strict";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";

test("volume flow display converts cubic metres per second to cfm without changing SI input", async () => {
  // Provide an unbound HTTP server so this SSR-only test never reserves an HMR port.
  const http = createHttpServer();
  const server = await createServer({
    server: { middlewareMode: true, hmr: { server: http } },
    optimizeDeps: { noDiscovery: true, entries: [] },
    appType: "custom",
  });
  try {
    const { default: UnitValue } = await server.ssrLoadModule(
      "/src/components/UnitValue.vue",
    );
    for (const [value, imperial, expected] of [
      [1, true, "2118.9 cfm"],
      [0, true, "0.0 cfm"],
      [1, false, "1 m³/s"],
    ] as const) {
      const props = { value, imperial, unit: "m³/s" };
      assert.equal(
        await renderToString(h(UnitValue, props)),
        `<span>${expected}</span>`,
      );
      assert.equal(props.value, value);
    }
  } finally {
    await server.close();
  }
});
