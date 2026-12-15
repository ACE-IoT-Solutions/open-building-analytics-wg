import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "economizer-render-lifecycle.spec.ts",
    "economizer-native.spec.ts",
    "economizer-w3.spec.ts",
  ],
  workers: 1,
  use: { baseURL: process.env.ECONOMIZER_BASE_URL || "http://127.0.0.1:4256" },
});
