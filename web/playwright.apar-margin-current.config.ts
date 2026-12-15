import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./browser",
  testMatch: [
    "apar-native.spec.ts",
    "apar-cache.spec.ts",
    "apar-retained.spec.ts",
    "source-worker.spec.ts",
    "source-profile.spec.ts",
    "source-screening.spec.ts",
    "playground/source-screening.spec.ts",
    "engine.spec.ts",
    "unitary/metadata.spec.ts",
    "vpacc-metadata.spec.ts",
  ],
  grepInvert: /meets warm performance budget/,
  use: { baseURL: "http://127.0.0.1:4233" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 4233",
    port: 4233,
    reuseExistingServer: false,
  },
});
