import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser/playground",
  timeout: 120_000,
  workers: 1,
  use: {
    baseURL: "http://127.0.0.1:54170",
    headless: true,
    actionTimeout: 10000,
  },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 54170 --strictPort",
    url: "http://127.0.0.1:54170",
    reuseExistingServer: false,
  },
  reporter: "list",
});
