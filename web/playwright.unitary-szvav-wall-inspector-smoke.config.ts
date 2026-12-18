import { defineConfig } from "@playwright/test";
if (
  process.env.SZDIAG_SMOKE_GO !== "FIRST_NON_TIMING_WALL_INSPECTOR_SMOKE" ||
  !process.env.SZDIAG_SMOKE_OUT ||
  !process.env.SZDIAG_SMOKE_INPUT_SHA256
)
  throw Error(
    "Preparation only: explicit separate non-timing inspector smoke GO/first output/input pin required",
  );
for (const arg of process.argv)
  if (
    [
      "--grep",
      "--grep-invert",
      "--shard",
      "--repeat-each",
      "--last-failed",
      "--only-changed",
    ].some((flag) => arg === flag || arg.startsWith(flag + "="))
  )
    throw Error("No smoke subset/repeat");
export default defineConfig({
  testDir: "./performance",
  testMatch: "unitary-szvav-wall-inspector-smoke.spec.ts",
  workers: 1,
  retries: 0,
  timeout: 120000,
  outputDir: process.env.SZDIAG_SMOKE_OUT + "-playwright",
  reporter: [
    ["list"],
    ["json", { outputFile: process.env.SZDIAG_SMOKE_OUT + "-playwright.json" }],
  ],
  use: { baseURL: process.env.SZVAV_BASE_URL || "http://127.0.0.1:4330" },
});
