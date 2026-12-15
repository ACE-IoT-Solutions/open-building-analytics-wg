import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: ["reset-trim-native.spec.ts", "reset-trim-performance.spec.ts"],
  workers: 1,
  use: { baseURL: process.env.RESET_TRIM_BASE_URL || "http://127.0.0.1:4260" },
});
