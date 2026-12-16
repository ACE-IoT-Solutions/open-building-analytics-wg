import { defineConfig } from "@playwright/test";
if (!process.env.FCU_OWNER_INPUTS || !process.env.FCU_OWNER_OBSERVED)
  throw new Error(
    "Owner proof requires the extracted 272 inputs and observed raw-byte baseline.",
  );
export default defineConfig({
  testDir: "./browser",
  testMatch: "unitary-fcu-owner.spec.ts",
  workers: 1,
  retries: 0,
  use: { baseURL: process.env.FCU_BASE_URL || "http://127.0.0.1:4312" },
});
