import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "chilled-water-schematic.spec.ts",
  grepInvert: /full CHW rule route/,
  workers: 1,
  retries: 0,
  maxFailures: 1,
  outputDir: process.env.CHW_PROOF + "/test-results",
  reporter: [
    ["list"],
    ["json", { outputFile: process.env.CHW_PROOF + "/browser-results.json" }],
  ],
  use: { baseURL: "http://127.0.0.1:4364", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --config vite.chilled-water-fixture.config.ts --host 127.0.0.1 --port 4364 --strictPort",
    url: "http://127.0.0.1:4364/tests/fixtures/chilled-water-schematic.html",
    reuseExistingServer: false,
  },
});
