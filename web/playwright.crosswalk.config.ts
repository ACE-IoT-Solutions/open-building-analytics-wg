import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./browser",
  testMatch: "crosswalk.spec.ts",
  workers: 1,
  retries: 0,
  use: {
    baseURL: process.env.OBA_CROSSWALK_BASE_URL || "http://127.0.0.1:4331",
  },
  outputDir: process.env.OBA_CROSSWALK_TEST_OUT || "./test-results/crosswalk",
});
