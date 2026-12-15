import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "apar-native.spec.ts",
    "apar-cache.spec.ts",
    "apar-retained.spec.ts",
    "apar-worker-latency.spec.ts",
    "apar-ui-latency.spec.ts",
  ],
  use: { baseURL: "http://127.0.0.1:4233" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 4233",
    port: 4233,
    reuseExistingServer: false,
  },
});
