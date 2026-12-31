// Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
import { defineConfig } from "@playwright/test";

// set E2E_API_PORT or E2E_WEB_PORT when something else on this machine holds the default
const API_PORT = Number(process.env.E2E_API_PORT || 8010);
const WEB_PORT = Number(process.env.E2E_WEB_PORT || 3110);
// the specs call the API directly; the test workers inherit this
process.env.E2E_API = `http://localhost:${API_PORT}`;

export default defineConfig({
  testDir: "../tests/e2e",
  timeout: 90_000,
  use: { baseURL: `http://localhost:${WEB_PORT}`, viewport: { width: 1440, height: 900 } },
  webServer: [
    {
      command: `uv run --no-sync uvicorn backend.main:app --port ${API_PORT}`,
      cwd: "..",
      url: `http://localhost:${API_PORT}/healthz`,
      env: {
        DATABASE_URL: "sqlite:///data/e2e.db",
        REPLAY_DIR: "data/e2e-replays",
        CORS_ORIGINS: `http://localhost:${WEB_PORT}`,
        RATE_LIMIT_AUTH_PER_MIN: "1000",  // every test is a new guest from the same address
      },
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      // a production build: `next dev` compiles each page on its first visit, which made the
      // first test to reach a page time out now and then
      command: `pnpm exec next build --turbopack && pnpm exec next start -p ${WEB_PORT}`,
      url: `http://localhost:${WEB_PORT}`,
      env: { NEXT_PUBLIC_API_URL: `http://localhost:${API_PORT}`, NEXT_DIST_DIR: ".next-e2e" },
      reuseExistingServer: false,
      timeout: 300_000,
    },
  ],
});
