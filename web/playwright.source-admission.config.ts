import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  use: { baseURL: "http://127.0.0.1:54184" },
  webServer: {
    command:
      "npm run build && npx vite preview --host 127.0.0.1 --port 54184 --strictPort",
    port: 54184,
    reuseExistingServer: false,
  },
});
