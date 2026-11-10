import { defineConfig } from "@playwright/test";

// The harness server (harness/serve.py) serves:
//   /            -> harness/pages
//   /widget-dist -> widget/dist           (run `just widget-build` first)
//   /published   -> $PUBLISHED_DIR        (fixtures now; pipeline output later)
export default defineConfig({
  testDir: ".",
  testMatch: "*.spec.ts",
  use: { baseURL: "http://localhost:8080" },
  projects: [{ name: "chromium", use: { browserName: "chromium" } }],
  webServer: {
    command: "python3 ../../harness/serve.py --port 8080",
    url: "http://localhost:8080/light.html",
    reuseExistingServer: false,
  },
});
