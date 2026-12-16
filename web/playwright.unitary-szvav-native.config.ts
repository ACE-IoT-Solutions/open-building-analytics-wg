import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "unitary-szvav-native.spec.ts",
    "unitary-szvav-lifecycle.spec.ts",
  ],
  workers: 1,
  retries: 0,
  use: { baseURL: process.env.SZVAV_BASE_URL || "http://127.0.0.1:4330" },
});
