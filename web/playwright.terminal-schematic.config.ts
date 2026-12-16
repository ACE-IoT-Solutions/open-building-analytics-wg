import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "terminal-schematic.spec.ts",
  workers: 1,
  retries: 0,
  outputDir: "/tmp/oba-w4-terminal-browser-role-selection-first-20261216",
  use: { baseURL: "http://127.0.0.1:4351", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 4351 --strictPort",
    url: "http://127.0.0.1:4351/tests/fixtures/terminal-schematic.html",
    reuseExistingServer: false,
  },
});
