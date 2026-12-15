import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: ["aircx-unavailable.spec.ts", "aircx-metadata.spec.ts"],
  workers: 1,
  use: { baseURL: "http://127.0.0.1:4223" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 4223 --strictPort",
    port: 4223,
    reuseExistingServer: false,
  },
});
