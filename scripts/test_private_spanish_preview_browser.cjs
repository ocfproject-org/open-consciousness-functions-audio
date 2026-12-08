/* Smoke the actual pinned preview and unchanged staged app-facing contracts. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const [, , url, file, stage] = process.argv;
const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
const normalize = (s) => s.trim().replace(/\s+/g, ' ');

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    for (const viewport of [{ width: 360, height: 740 }, { width: 1230, height: 900 }]) {
      const context = await browser.newContext({ viewport, javaScriptEnabled: false });
      try {
        const page = await context.newPage();
        const response = await page.goto(url);
        assert.equal(response.status(), 200);
        assert.equal(response.headers()['cache-control'], 'no-store');
        assert.match(response.headers()['x-robots-tag'], /noindex/);
        assert.equal(await page.locator('html').getAttribute('lang'), 'es');
        await page.getByRole('heading', { name: 'Nutricia: guion en español' }).waitFor();
        assert.match(await page.locator('header').innerText(), /no incluye audio en español/);
        const texts = await page.locator('main .event').allInnerTexts();
        assert.deepEqual(texts.map(normalize), doc.events.map((row) => normalize(row.text)));
        assert.equal(await page.locator('audio, video, script, link[rel=alternate]').count(), 0);
        const dimensions = await page.locator('html').evaluate((e) => [e.scrollWidth, e.clientWidth]);
        assert.equal(...dimensions);
        await page.keyboard.press('Tab');
        assert.match(await page.locator(':focus').innerText(), /guía original/);
        await page.keyboard.press('Enter');
        await page.waitForURL('**/functions/OCF-BOD-010/');
        assert.match(await page.locator('html').getAttribute('lang'), /^en(?:-US)?$/);
        for (const filename of [
          'catalog.json', 'browse-catalog.json', 'documentation-index.json', 'source.json', 'sitemap.xml',
        ]) {
          const original = await context.request.get(new URL('/' + filename, url).href);
          assert.equal(original.status(), 200);
          assert.deepEqual(await original.body(), fs.readFileSync(path.join(stage, filename)));
        }
        const draftLocale = await context.request.get(new URL('/es/', url).href);
        assert.equal(draftLocale.status(), 404);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  console.log('PASS Spanish script: 43 exact events on mobile and desktop without JavaScript, English return, machine data unchanged.');
})().catch((e) => { console.error(e); process.exitCode = 1; });
