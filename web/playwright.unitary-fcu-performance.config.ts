import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./performance",
  testMatch: "unitary-fcu.spec.ts",
  workers: 1,
  retries: 0,
  use: { baseURL: process.env.FCU_BASE_URL || "http://127.0.0.1:4305" },
});
