import { defineConfig } from "@playwright/test";
if (process.env.SZVAV_PROFILE_GO !== "FIRST_SZVAV_PRELUDE_630")
  throw Error("Preparation only: separate Root quiet GO required");
if (!process.env.SZVAV_PROFILE_OUT || !process.env.SZVAV_PROFILE_FREEZE)
  throw Error("Exclusive first output and pre-freeze receipt required");
for (const flag of [
  "--grep",
  "--grep-invert",
  "--shard",
  "--repeat-each",
  "--last-failed",
  "--only-changed",
])
  if (process.argv.some((arg) => arg === flag || arg.startsWith(flag + "=")))
    throw Error("No profile subset/repeat options");
export default defineConfig({
  testDir: "./performance",
  testMatch: "unitary-szvav-prelude-diagnostic.spec.ts",
  workers: 1,
  retries: 0,
  maxFailures: 0,
  timeout: 600000,
  outputDir: process.env.SZVAV_PROFILE_OUT + "/playwright",
  reporter: [
    ["list"],
    [
      "json",
      { outputFile: process.env.SZVAV_PROFILE_OUT + "/playwright.json" },
    ],
  ],
  use: { baseURL: process.env.SZVAV_BASE_URL || "http://127.0.0.1:4330" },
});
