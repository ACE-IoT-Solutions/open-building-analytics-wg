import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: ["minimum-oa-worker.spec.ts", "minimum-oa-ui.spec.ts"],
  workers: 1,
  maxFailures: 1,
  retries: 0,
  timeout: 120000,
  use: {
    baseURL: "http://127.0.0.1:4362",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  outputDir: process.env.OA_BROWSER_PROOF + "/test-results",
  reporter: [
    ["list"],
    ["json", { outputFile: process.env.OA_BROWSER_PROOF + "/results.json" }],
  ],
});
