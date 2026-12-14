import { defineConfig } from "@playwright/test";
export default defineConfig({
  projects: [
    {
      name: "catalog-ui",
      testDir: "./browser",
      testMatch: "library-catalog.spec.ts",
      use: { baseURL: "http://127.0.0.1:51987" },
    },
    {
      name: "base-path",
      testDir: "./catalog-browser",
      use: { baseURL: "http://127.0.0.1:51987" },
    },
  ],
  webServer: {
    command: "node browser/catalog-server.mjs",
    port: 51987,
    reuseExistingServer: false,
  },
});
