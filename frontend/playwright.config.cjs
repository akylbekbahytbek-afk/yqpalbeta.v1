const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  use: {
    baseURL: 'http://127.0.0.1:3000',
  },
  webServer: {
    command: 'npm run preview -- --host 127.0.0.1 --port 3000',
    port: 3000,
    reuseExistingServer: true,
    timeout: 120000,
  },
});
