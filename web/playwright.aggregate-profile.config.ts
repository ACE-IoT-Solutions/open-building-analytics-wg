import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "aggregate-profile-evidence.spec.ts",
  workers: 1,
  retries: 0,
  outputDir: "/tmp/oba-w8-aggregate-browser-first-20261216",
  use: { baseURL: "http://127.0.0.1:4362", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 4362 --strictPort",
    url: "http://127.0.0.1:4362/tests/fixtures/aggregate-profile-evidence.html",
    reuseExistingServer: false,
  },
});
