import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "vpacc-native.spec.ts",
    "vpacc-native-safety.spec.ts",
    "vpacc-native-performance.spec.ts",
  ],
  workers: 1,
  use: { baseURL: process.env.VPACC_BASE_URL || "http://127.0.0.1:4256" },
});
