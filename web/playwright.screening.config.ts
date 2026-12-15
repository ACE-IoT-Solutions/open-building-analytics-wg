import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser/playground",
  testMatch: "source-screening.spec.ts",
  workers: 1,
  use: { baseURL: "http://127.0.0.1:54343" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 54343",
    port: 54343,
    reuseExistingServer: false,
  },
});
