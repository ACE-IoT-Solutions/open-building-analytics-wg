import { defineConfig } from "@playwright/test";
if (!process.env.CHW_SITE || !process.env.CHW_PROOF) {
  throw new Error(
    "CHW_SITE and CHW_PROOF must name the retained site and proof directories",
  );
}
const site = "'" + process.env.CHW_SITE.replaceAll("'", "'\\''") + "'";
export default defineConfig({
  testDir: "./tests/browser",
  testMatch: "chilled-water-schematic.spec.ts",
  grep: /full CHW rule route/,
  workers: 1,
  retries: 0,
  maxFailures: 1,
  outputDir: process.env.CHW_PROOF + "/test-results",
  reporter: [
    ["list"],
    ["json", { outputFile: process.env.CHW_PROOF + "/browser-results.json" }],
  ],
  use: { baseURL: "http://127.0.0.1:4365", trace: "retain-on-failure" },
  webServer: {
    command: `node node_modules/vite/bin/vite.js preview --outDir ${site} --host 127.0.0.1 --port 4365 --strictPort`,
    port: 4365,
    reuseExistingServer: false,
  },
});
