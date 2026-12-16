import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: "unitary-szvav-capacity-ui.spec.ts",
  workers: 1,
  retries: 0,
  use: { baseURL: process.env.SZVAV_BASE_URL || "http://127.0.0.1:4330" },
});
