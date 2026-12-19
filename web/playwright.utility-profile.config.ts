import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "aggregate-profile-evidence.spec.ts",
  grep: /utility (actual|missing) /,
  workers: 1,
  retries: 0,
  maxFailures: 1,
  outputDir: "/tmp/oba-utility-aggregate-browser-third-20261218",
  use: { baseURL: "http://127.0.0.1:4387", trace: "retain-on-failure" },
  webServer: {
    command:
      "node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 4387 --strictPort",
    url: "http://127.0.0.1:4387/tests/fixtures/aggregate-profile-evidence.html",
    reuseExistingServer: false,
  },
});
