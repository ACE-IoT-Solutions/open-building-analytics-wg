import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser/unitary",
  workers: 1,
  use: { baseURL: "http://127.0.0.1:54371/mounted/" },
  webServer: {
    command:
      "npx vite preview --host 127.0.0.1 --port 54371 --strictPort --base /mounted/",
    url: "http://127.0.0.1:54371/mounted/",
    reuseExistingServer: false,
  },
});
