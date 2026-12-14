import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: ["learning.spec.ts", "later-lessons.spec.ts"],
  workers: 1,
  use: { baseURL: "http://127.0.0.1:4178" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 4178 --strictPort",
    port: 4178,
    reuseExistingServer: false,
  },
});
