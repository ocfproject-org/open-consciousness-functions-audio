const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { chromium } = require('playwright-core');

const source = path.resolve(process.argv[2]);
const plan = require('../docs/localization/native-apps-download-overlay.json');
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  let file = path.resolve(source, '.' + new URL(req.url, 'http://127.0.0.1').pathname);
  if (file !== source && !file.startsWith(source + '/')) return res.writeHead(404).end();
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file)) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});

(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const root = 'http://127.0.0.1:' + server.address().port + '/';
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM || chromium.executablePath() });
  const releasePrefix = 'https://github.com/ocfproject-org/ocf-app/releases/download/';
  const prefix = { 'en-US': '', es: 'es/', 'pt-BR': 'pt-br/' };
  const picker = '#ocf-staging-language';
  try {
    for (const [width, theme] of [[375, 'dark'], [1440, 'light']]) {
      const ctx = await browser.newContext({ locale: 'en-US', viewport: { width, height: 900 } });
      await ctx.addInitScript(theme => {
        if (!sessionStorage.getItem('install-test')) {
          localStorage.setItem('ocf-theme', theme);
          sessionStorage.setItem('install-test', 'yes');
        }
      }, theme);
      await ctx.route('**/*', route => route.request().url().startsWith(root) ? route.continue() : route.abort());
      const page = await ctx.newPage();
      await page.goto(root + 'native-apps/');
      for (const lang of ['en-US', 'es', 'pt-BR', 'en-US']) {
        if (await page.locator('html').getAttribute('lang') !== lang) {
          const detail = page.locator(picker + ' details');
          if (await detail.getAttribute('open') === null) await detail.locator('summary').click();
          await page.locator(picker + ' select').selectOption(lang);
          await page.locator(picker + ' button').click();
        }
        await page.waitForURL(root + prefix[lang] + 'native-apps/');
        assert.equal(await page.locator('html').getAttribute('lang'), lang);
        assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
        const article = page.locator('main article.docs-content');
        assert.equal(await article.count(), 1);
        const expected = Object.values(plan.sections[lang]).flatMap(markdown =>
          Array.from(markdown.matchAll(/\[[^\]]+\]\(([^)]+)\)/g), m => m[1])
        ).filter(href => href.startsWith(releasePrefix)).sort();
        const links = (await article.locator('a').evaluateAll(nodes => nodes.map(a => a.getAttribute('href'))))
          .filter(href => href.startsWith(releasePrefix)).sort();
        assert.deepEqual(links, expected, lang);
        assert.equal(links.length, 14);
        assert.equal(await article.locator('a[href="https://play.google.com/apps/testing/org.ocfproject.ocf"]').count(), 1);
        assert.equal(await article.locator('a[href="https://docs.sidestore.io/docs/installation"]').count(), 1);
        assert.equal(await article.locator('a[href="https://github.com/ocfproject-org/ocf-app-labs/releases"]').count(), 1);
        assert.ok((await article.innerText()).includes('Stillwater 3D'));
        const copy={
          'en-US':['Visualizer','optional visuals to audio in OCF','The Windows download does not include the Visualizer.'],
          es:['Visualizador','efectos visuales opcionales al audio de OCF','La descarga para Windows no incluye el visualizador.'],
          'pt-BR':['Visualizador','efeitos visuais opcionais ao áudio do OCF','O download para Windows não inclui o visualizador.']
        };
        const [name,optional,windows]=copy[lang];
        const text=await article.innerText();
        assert.equal((await article.locator('strong').allTextContents()).filter(x=>x===name).length,2);
        assert.equal(text.split(optional).length-1,2);
        assert.ok(text.replace(/\s+/g,' ').includes(windows));
        assert.equal(text.split('Original MilkDrop').length-1,2);
        assert.ok(!/Eyes Open/i.test(text) && text.includes('TestFlight'));
        assert.equal(await article.locator('h2#macos').count(), 1);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'overflow');
      }
      await ctx.close();
      console.log(width + 'px ' + theme + ': EN/ES/PT installer links, theme and route switching preserved');
    }
  } finally {
    await browser.close();
    server.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
