const { defineConfig } = require('@playwright/test');
const site = process.env.OCF_PRIVATE_PREVIEW_SITE;
if (!site) throw new Error('An explicit private preview directory is required.');
module.exports = defineConfig({
  testDir: './browser-tests',
  testMatch: '**/*.private-preview.spec.js',
  workers: 1,
  reporter: 'list',
  outputDir: 'browser-artifacts/private-preview-test-output',
  use: { baseURL: 'http://127.0.0.1:42915/', browserName: 'chromium', trace: 'retain-on-failure' },
  webServer: {
    command: 'python3 -m http.server 42915 --bind 127.0.0.1 --directory "$SITE_DIR"',
    url: 'http://127.0.0.1:42915/',
    reuseExistingServer: false,
    env: { SITE_DIR: site },
  },
});
