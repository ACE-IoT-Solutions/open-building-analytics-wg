import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: ["source-profile.spec.ts", "source-worker.spec.ts"],
  workers: 1,
  use: { baseURL: "http://127.0.0.1:54183" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 54183 --strictPort",
    port: 54183,
    reuseExistingServer: false,
  },
});
