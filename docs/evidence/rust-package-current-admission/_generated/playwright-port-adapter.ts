import { defineConfig } from "/tmp/oba-rust-package-20261214/web/node_modules/@playwright/test/index.mjs";
import base from "/tmp/oba-rust-package-20261214/web/playwright.config";
export default defineConfig({
  ...base,
  testDir: "/tmp/oba-rust-package-20261214/web/browser",
  use: { ...base.use, baseURL: "http://127.0.0.1:4197" },
  webServer: {
    command: "npx vite preview --host 127.0.0.1 --port 4197 --strictPort",
    cwd: "/tmp/oba-rust-package-20261214/web",
    port: 4197,
    reuseExistingServer: false,
  },
});
