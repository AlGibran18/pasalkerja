import { defineConfig } from "@playwright/test";

const port = 8123;

/** The built page on the real server, which has no key here. Tests answer `/ask` themselves. */
export default defineConfig({
  testDir: "tests",
  forbidOnly: true,
  fullyParallel: true,
  use: { baseURL: `http://localhost:${port}`, locale: "id-ID", timezoneId: "Asia/Jakarta" },
  webServer: {
    command: `uv run pasalkerja serve --port ${port}`,
    cwd: "..",
    env: { GEMINI_API_KEY: "" },
    url: `http://localhost:${port}/health`,
    timeout: 120_000,
  },
});
