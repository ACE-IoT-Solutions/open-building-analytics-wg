import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: ["economizer-native.spec.ts"],
  workers: 1,
  use: { baseURL: "http://127.0.0.1:4233" },
});
