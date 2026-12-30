import { defineConfig } from "@playwright/test";

const url = "http://localhost:4173/macedonian-software-translation/";

export default defineConfig({
  testDir: "tests",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  reporter: "list",
  use: { baseURL: url },
  webServer: { command: "node build/serve.ts", url, reuseExistingServer: !process.env.CI },
});
