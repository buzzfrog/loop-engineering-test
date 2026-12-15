const { defineConfig } = require("@playwright/test");

module.exports = defineConfig({
  testDir: "./tests",
  testMatch: "landing-page.spec.js",
  workers: 1,
  use: {
    headless: true,
  },
});
