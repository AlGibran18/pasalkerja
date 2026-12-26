import { defineConfig } from "@playwright/test";

const port = 8123;
const demoPort = 8124;

/** The built page on the real server, which has no key here. Tests answer `/ask` themselves. */
export default defineConfig({
  testDir: "tests",
  forbidOnly: true,
  fullyParallel: true,
  use: { locale: "id-ID", timezoneId: "Asia/Jakarta" },
  projects: [
    { name: "web", testMatch: "web.spec.ts", use: { baseURL: `http://localhost:${port}` } },
    { name: "demo", testMatch: "demo.spec.ts", use: { baseURL: `http://localhost:${demoPort}` } },
  ],
  webServer: [
    {
      command: `uv run pasalkerja serve --port ${port}`,
      cwd: "..",
      env: { GEMINI_API_KEY: "" },
      url: `http://localhost:${port}/health`,
      // A fresh machine downloads the model and builds the index first, about two minutes on CI.
      timeout: 300_000,
    },
    {
      command: `npx vite preview --mode demo --strictPort --port ${demoPort}`,
      url: `http://localhost:${demoPort}/pasalkerja/`,
    },
  ],
});
