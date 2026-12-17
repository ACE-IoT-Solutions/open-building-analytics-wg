import { defineConfig } from "@playwright/test";
const preview = "npx vite preview --host 127.0.0.1 --port 4173 --strictPort";

export default defineConfig({
  testDir: "./browser",
  use: { baseURL: "http://127.0.0.1:4173" },
  webServer: {
    command:
      process.env.OBA_PLAYWRIGHT_USE_DIST === "1"
        ? preview
        : `npm run build && ${preview}`,
    timeout: 180_000,
    port: 4173,
    reuseExistingServer: !process.env.CI,
  },
});
