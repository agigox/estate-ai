import { defineConfig } from "@playwright/test";

// Test an already running EstateAI release. Port 3001 is reserved for Toprac.
const target = new URL(process.env.ESTATEAI_BASE_URL ?? "http://127.0.0.1:3003");
if (target.port === "3001") throw new Error("Port 3001 is reserved for Toprac.");

export default defineConfig({
  testDir: "./e2e", workers: 1, reporter: "list",
  use: { baseURL: target.origin, channel: "chrome", headless: true,
    viewport: { width: 1200, height: 1100 }, locale: "fr-FR", trace: "retain-on-failure" },
});
