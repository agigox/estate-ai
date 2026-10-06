import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:3001",
    channel: "chrome",
    headless: false,
    viewport: { width: 1440, height: 1000 },
    locale: "fr-FR",
    trace: "retain-on-failure",
  },
  webServer: {
    command: "npm run start",
    url: "http://127.0.0.1:3001",
    reuseExistingServer: false,
    timeout: 60_000,
  },
});
