import { defineConfig } from "@playwright/test";

// Use the existing local app on its dedicated port; never start on Toprac's port.
export default defineConfig({
  testDir: "./e2e", workers: 1, reporter: "list",
  use: { baseURL: "http://127.0.0.1:3003", channel: "chrome", headless: true,
    viewport: { width: 1200, height: 1100 }, locale: "fr-FR", trace: "retain-on-failure" },
});
