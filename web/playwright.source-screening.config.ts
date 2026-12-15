import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: "source-screening.spec.ts",
  use: { baseURL: "http://127.0.0.1:54196" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 54196 --strictPort",
    port: 54196,
    reuseExistingServer: false,
  },
});
