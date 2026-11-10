import { expect, test } from "@playwright/test";

test("published data is served with CORS and supports range requests", async ({
  request,
}) => {
  const res = await request.get("/published/manifest.json");
  expect(res.ok()).toBeTruthy();
  expect(res.headers()["access-control-allow-origin"]).toBe("*");

  const ranged = await request.get("/published/manifest.json", {
    headers: { Range: "bytes=0-9" },
  });
  expect(ranged.status()).toBe(206); // PMTiles depends on this
});

test("widget upgrades on a plain host page", async ({ page }) => {
  await page.goto("/light.html");
  await expect
    .poll(() =>
      page.evaluate(
        () => !!document.querySelector("energy-dashboard")?.shadowRoot,
      ),
    )
    .toBe(true);
});

test("host CSS variables recolour the widget (dark page)", async ({ page }) => {
  await page.goto("/dark.html");
  // Playwright CSS selectors pierce open shadow roots.
  await expect(page.locator("energy-dashboard .root")).toHaveCSS(
    "background-color",
    "rgb(17, 24, 39)",
  );
});

test("hostile global CSS does not break the widget", async ({ page }) => {
  await page.goto("/hostile-css.html");
  await expect(page.locator("energy-dashboard .root")).toBeVisible();
});

// TODO as you build: prefilter attrs render data, each view works, timelapse plays,
// iframe variant resizes, keyboard navigation / axe checks.
