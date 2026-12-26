// Capture real website screenshots from a verified local four-language artifact.
// No external network requests, personal browser profiles, or deployment.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { chromium } = require('playwright-core');

const [siteArg, outputArg, version] = process.argv.slice(2);
assert.ok(siteArg && outputArg && /^alpha\.[1-9][0-9]*$/.test(version),
  'Usage: node scripts/capture_website_screenshots.cjs VERIFIED_SITE OUTPUT_DIR alpha.N');
const root = fs.realpathSync(siteArg);
fs.mkdirSync(outputArg, { recursive: true });
const target = fs.realpathSync(outputArg);
assert.ok(target !== root && !target.startsWith(root + path.sep),
  'Do not write captures into the verified Pages artifact');
assert.ok(fs.existsSync(path.join(root, 'site-build-receipt.json')),
  'Supply an independently verified generated site');
const name = version.replace('.', '');
const captures = [
  { route: 'native-apps/', locale: 'en-US', width: 390, height: 844,
    theme: 'dark', file: `installer-en-${name}-mobile.png`, title: 'Install OCF apps' },
  { route: 'fr/learn/', locale: 'fr-FR', width: 1280, height: 800,
    theme: 'light', file: `learn-fr-${name}-desktop.png`, title: 'Apprendre' },
];
for (const capture of captures) {
  assert.ok(!fs.existsSync(path.join(target, capture.file)),
    'Use a fresh output directory to avoid overwriting reviewed screenshots');
}
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css',
  '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png',
  '.svg': 'image/svg+xml', '.webp': 'image/webp' };
const server = http.createServer((req, res) => {
  let file = path.resolve(root, '.' + new URL(req.url, 'http://127.0.0.1').pathname);
  if (file !== root && !file.startsWith(root + path.sep)) return res.writeHead(404).end();
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file)) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});

(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch({ headless: true,
    executablePath: process.env.CHROMIUM || chromium.executablePath() });
  try {
    for (const capture of captures) {
      const ctx = await browser.newContext({ locale: capture.locale,
        viewport: { width: capture.width, height: capture.height }, deviceScaleFactor: 1 });
      try {
        await ctx.addInitScript(theme => localStorage.setItem('ocf-theme', theme), capture.theme);
        await ctx.route('**/*', route => route.request().url().startsWith(base)
          ? route.continue() : route.abort());
        const page = await ctx.newPage();
        const errors = [];
        page.on('pageerror', error => errors.push(error.message));
        await page.goto(base + capture.route, { waitUntil: 'networkidle' });
        assert.ok((await page.locator('h1').innerText()).includes(capture.title));
        assert.equal(await page.locator('html').getAttribute('lang'),
          capture.locale === 'fr-FR' ? 'fr' : 'en-US');
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        assert.deepEqual(errors, []);
        if (capture.route === 'native-apps/') {
          assert.ok(await page.locator(`a[href*="/v0.1.0-${version}/"]`).count() >= 10,
            'Installer route does not match requested screenshot release');
        }
        await page.screenshot({ path: path.join(target, capture.file), animations: 'disabled' });
        console.log(`${capture.file}: ${capture.width}x${capture.height}, ${capture.route}, ${capture.theme}`);
      } finally {
        await ctx.close();
      }
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch(error => { console.error(error); server.close(); process.exitCode = 1; });
