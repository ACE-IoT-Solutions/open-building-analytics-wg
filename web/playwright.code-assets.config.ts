import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser/code-assets",
  workers: 1,
  timeout: 60000,
  use: {
    baseURL: "http://127.0.0.1:54170/mounted/",
    permissions: ["clipboard-read", "clipboard-write"],
  },
  webServer: {
    command:
      "npx vite preview --host 127.0.0.1 --port 54170 --strictPort --base /mounted/",
    url: "http://127.0.0.1:54170/mounted/",
    reuseExistingServer: false,
  },
});
