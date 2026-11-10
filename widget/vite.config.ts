import { defineConfig } from "vitest/config";

// One embeddable bundle: <script src=".../energy-dashboard.iife.js"></script>
// (an ES module build is emitted too, for hosts that use bundlers).
export default defineConfig({
  build: {
    lib: {
      entry: "src/index.ts",
      name: "EnergyDashboard",
      formats: ["es", "iife"],
      fileName: (format) => `energy-dashboard.${format}.js`,
    },
  },
  test: {
    environment: "happy-dom",
    include: ["tests/**/*.test.ts"],
  },
});
