import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  use: { baseURL: "http://127.0.0.1:54186" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 54186 --strictPort",
    port: 54186,
    reuseExistingServer: false,
  },
});
