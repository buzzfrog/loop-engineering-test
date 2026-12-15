const { test, expect } = require("@playwright/test");
const path = require("path");
const { pathToFileURL } = require("url");

const pageUrl = pathToFileURL(path.resolve(__dirname, "..", "index.html")).href;

for (const viewport of [{ width: 375, height: 812 }, { width: 1280, height: 800 }]) {
  test(`has no horizontal overflow at ${viewport.width}px`, async ({ page }) => {
    await page.setViewportSize(viewport);
    await page.goto(pageUrl);

    const overflow = await page.evaluate(() => ({
      documentWidth: document.documentElement.scrollWidth,
      viewportWidth: document.documentElement.clientWidth,
    }));

    expect(overflow.documentWidth).toBeLessThanOrEqual(overflow.viewportWidth);
  });
}

