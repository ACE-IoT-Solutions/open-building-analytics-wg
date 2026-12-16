import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "hot-water-schematic.spec.ts",
  workers: 1,
  retries: 0,
  outputDir: "/tmp/oba-w4-hot-water-browser-first-20261216",
  use: { baseURL: "http://127.0.0.1:4361", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 4361 --strictPort",
    url: "http://127.0.0.1:4361/tests/fixtures/hot-water-schematic.html",
    reuseExistingServer: false,
  },
});
