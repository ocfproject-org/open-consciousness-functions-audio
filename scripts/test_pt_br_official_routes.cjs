const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require('playwright-core');
const mount = '/';
const stage = path.resolve(process.argv[2]);
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.txt': 'text/plain; charset=utf-8' };
const server = http.createServer((req, res) => {
  const route = new URL(req.url, 'http://127.0.0.1').pathname;
  if (!route.startsWith(mount)) return res.writeHead(404).end();
  let file = path.resolve(stage, route.slice(mount.length));
  if (file !== stage && !file.startsWith(stage + '/')) return res.writeHead(404).end();
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file)) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(file).pipe(res);
});
(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const root = 'http://127.0.0.1:' + server.address().port + mount;
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM || chromium.executablePath(),
    headless: true, args: ['--mute-audio', '--disable-background-networking']});
  const go = async (page, route) => {
    await page.goto(root + route, {waitUntil: 'commit'}).catch(e => {if (!String(e).includes('ERR_ABORTED')) throw e;});
  };
  const picker = 'header.site-header > #ocf-staging-language';
  const open = async page => {
    const detail = page.locator(picker + ' details');
    if (await detail.getAttribute('open') === null) await detail.locator('summary').click();
  };
  const fits = async (page, target) => {
    const rect = await page.locator(target).boundingBox();
    assert.ok(rect && rect.x >= 0 && rect.x + rect.width <= page.viewportSize().width + 1, JSON.stringify(rect));
  };
  const choose = async (page, id) => {
    await open(page);
    await page.locator(picker + ' select').selectOption(id);
    await page.locator(picker + ' button').click();
  };
  try {
    for (const [width, theme] of [[320,'dark'],[360,'black'],[390,'dark'],[1080,'light'],[1081,'light'],[1280,'light']]) {
      const ctx = await browser.newContext({locale:'pt-BR', viewport:{width,height:900}});
      await ctx.route('**/*', r => r.request().url().startsWith(root) ? r.continue() : r.abort());
      await ctx.addInitScript(theme => {
        if (!sessionStorage.getItem('setup')) {
          localStorage.setItem('ocf-theme', theme);
          sessionStorage.setItem('setup', 'yes');
        }
      }, theme);
      const page = await ctx.newPage(), errors = [];
      page.on('pageerror', e => errors.push(e.message));
      const route = 'functions/OCF-BOD-003/?edition=0.3.0#listening';
      await go(page, route);
      await page.waitForURL(root + 'pt-br/' + route);
      assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
      assert.equal(await page.locator('html').getAttribute('lang'), 'pt-BR');
      assert.match(await page.locator('meta[name="robots"]').first().getAttribute('content'), /noindex/);
      await fits(page, picker);
      await open(page);
      await fits(page, picker + ' .ocf-language-panel');
      assert.equal(await page.locator(picker + ' select').inputValue(), 'auto');
      await choose(page, 'es');
      await page.waitForURL(root + 'es/' + route);
      assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
      await go(page, 'functions/');
      await page.waitForURL(root + 'es/functions/');
      await choose(page, 'en-US');
      await page.waitForURL(root + 'functions/');
      await page.reload();
      assert.equal(page.url(),root + 'functions/');
      await choose(page, 'auto');
      await page.waitForURL(root + 'pt-br/functions/');
      assert.equal(await page.evaluate(() => localStorage.getItem('ocf-site-language')), null);
      await go(page, 'pt-br/preparation-learning/');
      await page.waitForURL(root + 'pt-br/preparation-learning/');
      assert.equal(await page.locator('html').getAttribute('data-theme'),theme);
      await go(page, 'experiments/shared-clips-test/');
      await page.waitForURL(root + 'experiments/shared-clips-test/');
      assert.deepEqual(errors, []);
      await ctx.close();
      console.log(width + 'px ' + theme + ': same guide in BR/ES/EN, no overflow, persistence, Browser default, untranslated fallback');
    }
    for (const locale of ['en-US','pt-PT','pt','fr-FR','es-MX']) {
      const ctx = await browser.newContext({locale});
      const p = await ctx.newPage();
      await go(p, '');
      await p.waitForURL(root + (locale === 'es-MX' ? 'es/' : ''));
      await go(p, 'pt-br/');
      await p.waitForURL(root+'pt-br/');
      await ctx.close();
    }

    const audit = await browser.newContext({locale:'pt-BR'});
    await audit.route('**/*', r => r.request().url().startsWith(root) ? r.continue() : r.abort());
    const gather = (folder, predicate) => fs.readdirSync(folder,{withFileTypes:true}).flatMap(entry => {
      const file = path.join(folder,entry.name);
      return entry.isDirectory() ? gather(file,predicate) : predicate(file) ? [file] : [];
    });
    const pages = gather(path.join(stage,'pt-br'), f => f.endsWith('/index.html'));
    const transcripts = gather(path.join(stage,'pt-br/transcriptions'), f => f.endsWith('.txt'));
    assert.equal(pages.length,90); assert.equal(transcripts.length,60);
    const admittedPages = new Map();
    for(const file of [...pages,...transcripts]){
      const isPage = file.endsWith('/index.html');
      const url = root + path.relative(stage,file).replace(/index\.html$/,'');
      const response = await audit.request.get(url);
      assert.equal(response.status(),200,url);
      const text = await response.text();
      if(isPage) {
        assert.match(text,/meta name="robots" content="noindex[,"]/);
        admittedPages.set(url, text);
      }
      else assert.ok(text.trim().length > 250,url);
    }

    // The old private paired-preview test checked all 59 function handoffs.
    // Verify that stronger inventory on the actual admitted public-layout
    // artifact, not a second renderer or a different English/locale snapshot.
    const guideId = /^OCF-[A-Z]+-[0-9]{3}$/;
    const guideIds = prefix => fs.readdirSync(path.join(stage,prefix,'functions'),{withFileTypes:true})
      .filter(entry => entry.isDirectory() && guideId.test(entry.name) &&
        fs.existsSync(path.join(stage,prefix,'functions',entry.name,'index.html')))
      .map(entry => entry.name).sort();
    const canonicalIds = guideIds('');
    assert.equal(canonicalIds.length,59,'pinned English guide inventory');
    const read = async route => {
      const url = root + route;
      if (admittedPages.has(url)) return admittedPages.get(url);
      const response = await audit.request.get(url);
      assert.equal(response.status(),200,url);
      return response.text();
    };
    for(const [prefix,locale,cue] of [
      ['es','es','Activa tu energía'],
      ['pt-br','pt-BR','Ative a energização'],
    ]){
      assert.deepEqual(guideIds(prefix),canonicalIds,locale+' exact guide IDs');
      const index = await read(prefix+'/functions/');
      const linkPattern = new RegExp('href="/'+prefix+'/functions/(OCF-[A-Z]+-[0-9]{3})/"','g');
      const linkedIds = [...new Set([...index.matchAll(linkPattern)].map(m=>m[1]))].sort();
      assert.deepEqual(linkedIds,canonicalIds,locale+' every guide linked from Browse');
      for(let offset=0;offset<canonicalIds.length;offset+=10){
        await Promise.all(canonicalIds.slice(offset,offset+10).map(async id=>{
          const route = prefix+'/functions/'+id+'/';
          const body = await read(route);
          assert.ok(body.includes('<html lang="'+locale+'"'),route+' document locale');
          assert.match(body, /<meta name="robots" content="noindex[,"]/,route+' remains provisional');
          assert.match(body, /id="cues"/,route+' cue section');
          assert.match(body, /class="spoken-cue"/,route+' spoken cue');
          assert.match(body, /data-prompt-key="hplus\.function\./,route+' complete source-based session');
        }));
      }
      const handset = await browser.newContext({locale,viewport:{width:360,height:780}});
      try {
        await handset.route('**/*', r => r.request().url().startsWith(root) ? r.continue() : r.abort());
        const page = await handset.newPage();
        await go(page,prefix+'/functions/OCF-FND-001/');
        await page.waitForURL(root+prefix+'/functions/OCF-FND-001/');
        assert.equal((await page.locator('.command-block .spoken-cue').first().innerText()).trim(),cue);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),
          locale+' representative cue fits handset');
      } finally {await handset.close();}
      console.log(locale+': all 59 canonical function handoffs, source-based session, exact mobile cue');
    }
    const stereo = await audit.newPage();
    await stereo.goto(root+'es/listening/stereo-check/');
    assert.match(await stereo.locator('h1').innerText(),/Comprueba el canal izquierdo y el derecho/);
    assert.equal(await stereo.locator('#stereo-test').count(),1);
    await audit.close();
    console.log('90 Portuguese pages (all noindex), 60 transcripts, and standalone Spanish Stereo Check respond at the official root');
    const ctx = await browser.newContext({locale:'pt-BR',javaScriptEnabled:false});
    const p = await ctx.newPage();
    await go(p, '');
    await p.waitForURL(root);
    await open(p);
    await p.locator(picker + ' noscript a[lang="pt-BR"]').click();
    await p.waitForURL(root+'pt-br/');
    await ctx.close();
    console.log('Exact pt-BR auto-match; no generic Portuguese or pt-PT redirect; direct PT links and JS-off access work');
  } finally {
    await browser.close();
    server.close();
  }
})().catch(e => {console.error(e);process.exitCode=1});
