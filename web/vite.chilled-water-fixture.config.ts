import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
export default defineConfig({
  plugins: [vue()],
  base: "./",
  cacheDir:
    (process.env.CHW_PROOF || "/tmp/oba-w4-chilled-water-static-20261216") +
    "/browser-vite-cache",
  server: { fs: { allow: [".."] } },
});
