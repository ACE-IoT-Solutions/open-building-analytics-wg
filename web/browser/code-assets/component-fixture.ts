/** Test-only production mount of the real component; never included in portal output. */
import {
  mkdtempSync,
  writeFileSync,
  readFileSync,
  rmSync,
  realpathSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join, extname } from "node:path";
import { build } from "vite";
import vue from "@vitejs/plugin-vue";
import type { Page } from "@playwright/test";
export async function mountSourceFixture(page: Page, card: unknown) {
  const root = realpathSync(
    mkdtempSync(join(tmpdir(), "oba-source-component-")),
  );
  writeFileSync(
    join(root, "index.html"),
    '<!doctype html><html lang="en"><head><title>Test-only source mount</title></head><body><div id="app"></div><script type="module" src="./main.ts"></script></body></html>',
  );
  writeFileSync(
    join(root, "main.ts"),
    `
    import { createApp, ref, h, nextTick } from "vue";
    import ImplementationCode from ${JSON.stringify(resolve("src/components/ImplementationCode.vue"))};
    const rule = ref(${JSON.stringify(card)});
    createApp({ setup: () => () => h(ImplementationCode, { rule: rule.value, language: "cdl" }) }).mount("#app");
    window.replaceSourceRule = async value => { rule.value = value; await nextTick(); };
  `,
  );
  await build({
    configFile: false,
    root,
    base: "./",
    plugins: [vue()],
    logLevel: "silent",
    resolve: {
      alias: {
        vue: resolve("node_modules/vue/dist/vue.runtime.esm-bundler.js"),
      },
    },
    build: { outDir: join(root, "dist") },
  });
  await page.route("**/__source-fixture/**", async (route) => {
    const relative = new URL(route.request().url()).pathname.split(
      "/__source-fixture/",
    )[1];
    const path = relative.startsWith("implementation-code/")
      ? resolve("public", relative)
      : resolve(root, "dist", relative);
    try {
      await route.fulfill({
        body: readFileSync(path),
        contentType:
          extname(path) === ".js"
            ? "application/javascript"
            : extname(path) === ".css"
              ? "text/css"
              : extname(path) === ".html"
                ? "text/html"
                : "application/json",
      });
    } catch {
      await route.fulfill({ status: 404, body: "Missing test fixture asset" });
    }
  });
  return () => rmSync(root, { recursive: true, force: true });
}
