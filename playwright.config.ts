import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  fullyParallel: false,
  workers: 1,
  timeout: 90_000,
  expect: { timeout: 10_000 },
  reporter: "list",
  use: {
    baseURL: "http://localhost:3000",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    ...devices["Desktop Chrome"],
    // Use installed Chrome on Windows; Playwright Chromium elsewhere.
    channel: process.platform === "win32" ? "chrome" : undefined,
  },
  webServer: {
    command: "npm run dev -- --hostname localhost",
    url: "http://localhost:3000/medecin",
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
});
