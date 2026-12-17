import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
export default defineConfig({
  plugins: [vue()],
  base: "./",
  cacheDir:
    (process.env.CW3_PROOF || "/tmp/oba-cw3-measurement-context-20261217") +
    "/browser-vite-cache",
  server: { fs: { allow: [".."] } },
});
