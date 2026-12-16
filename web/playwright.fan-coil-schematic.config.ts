import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "fan-coil-schematic.spec.ts",
  workers: 1,
  retries: 0,
  outputDir: "/tmp/oba-w4-fcu-browser-first-20261216",
  use: { baseURL: "http://127.0.0.1:4360", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 4360 --strictPort",
    url: "http://127.0.0.1:4360/tests/fixtures/fan-coil-schematic.html",
    reuseExistingServer: false,
  },
});
