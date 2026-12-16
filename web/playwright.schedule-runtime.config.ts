import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "schedule-runtime-native.spec.ts",
    "schedule-runtime-atomic.spec.ts",
    "schedule-runtime-editor.spec.ts",
    "schedule-runtime-performance.spec.ts",
  ],
  workers: 1,
  use: {
    baseURL: process.env.SCHEDULE_RUNTIME_BASE_URL || "http://127.0.0.1:4286",
  },
});
