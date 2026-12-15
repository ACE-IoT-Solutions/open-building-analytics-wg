import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "aircx-native.spec.ts",
    "aircx-exact-json.spec.ts",
    "aircx-configuration.spec.ts",
  ],
  workers: 1,
  use: { baseURL: "http://127.0.0.1:4221" },
});
