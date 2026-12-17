import { defineConfig } from "@playwright/test";
if (!process.env.CW3_PROOF)
  throw new Error("CW3_PROOF must name the retained proof directory");
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "cooling-tower-schematic.spec.ts",
  workers: 1,
  retries: 0,
  maxFailures: 1,
  outputDir: process.env.CW3_PROOF + "/test-results",
  reporter: [
    ["list"],
    ["json", { outputFile: process.env.CW3_PROOF + "/browser-results.json" }],
  ],
  use: { baseURL: "http://127.0.0.1:4366", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --config vite.cooling-tower-fixture.config.ts --host 127.0.0.1 --port 4366 --strictPort",
    url: "http://127.0.0.1:4366/tests/fixtures/cooling-tower-schematic.html",
    reuseExistingServer: false,
  },
});
