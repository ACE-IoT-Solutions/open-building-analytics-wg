import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: "aircx-metadata.spec.ts",
  workers: 1,
  use: { baseURL: "http://127.0.0.1:4219" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 4219 --strictPort",
    port: 4219,
    reuseExistingServer: false,
  },
});
