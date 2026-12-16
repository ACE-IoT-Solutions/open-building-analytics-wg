import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "unitary-fcu-native.spec.ts",
    "unitary-fcu-examples.spec.ts",
    "unitary-fcu-lifecycle.spec.ts",
    "unitary-fcu-capacity.spec.ts",
    "unitary-fcu-performance-cohorts.spec.ts",
  ],
  workers: 1,
  retries: 0,
  use: { baseURL: process.env.FCU_BASE_URL || "http://127.0.0.1:4302" },
});
