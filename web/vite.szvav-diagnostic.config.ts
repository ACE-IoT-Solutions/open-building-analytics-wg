/** Explicit diagnostic build ONLY; no change to ordinary Vite configuration. */
import { realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { defineConfig, type Plugin } from "vite";
import vue from "@vitejs/plugin-vue";
import { transformWorker } from "./performance/szvav-diagnostic/transform";
const path = (name: string) =>
  realpathSync(fileURLToPath(new URL(name, import.meta.url)));
function diagnostic(): Plugin {
  return {
    name: "szvav-explicit-diagnostic-prelude",
    enforce: "pre",
    transform(source, id) {
      const raw = id.split("?")[0];
      if (raw.startsWith("\0")) return;
      const name = (() => {
        try {
          return realpathSync(raw);
        } catch {
          return raw;
        }
      })();
      if (name === path("./src/workers/unitarySZVAV.worker.ts"))
        return transformWorker(
          source,
          path("./performance/szvav-diagnostic/prelude.ts"),
          path("./performance/szvav-diagnostic/events.ts"),
        );
      if (name === path("./src/main.ts"))
        return (
          `import ${JSON.stringify(path("./performance/szvav-diagnostic/main-prelude.ts"))};\n` +
          source
        );
    },
  };
}
export default defineConfig({
  plugins: [diagnostic(), vue()],
  worker: { plugins: () => [diagnostic()] },
  base: "./",
  build: { outDir: "dist-szvav-diagnostic" },
});
