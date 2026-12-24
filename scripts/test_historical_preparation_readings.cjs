/* Actual root-mounted historical cue acceptance, no deploy or remote pack access. */
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { chromium } = require('playwright-core');

const root = path.resolve(process.argv[2] || '.');
const pinned = (name, expected) => {
  const data = fs.readFileSync(path.join(__dirname, '..', name));
  const hash = crypto.createHash('sha1').update(`blob ${data.length}\0`).update(data).digest('hex');
  assert.equal(hash, expected, name);
  return JSON.parse(data);
};
const pack = pinned('docs/localization/historical-human-plus-cues.json', '27f81235a73649e7430287ab0e4054d4399922f6');
const originals = pinned('scripts/morning_originals.json', 'fe0d99859c3e6a43e4fee85a28d7ef2e4ad2eac5');
assert.equal(originals.rows.length, 65);
const reference = originals.rows.find(row => row.id === 'hplus-attention-booklet');
assert(reference);
const label = (id, lang) => {
  const row = pack.rows[id][lang];
  return `${row.title} — ${row.cue} (${pack.conventions[lang].label})`;
};
const server = http.createServer((req, res) => {
  let file = path.resolve(root, '.' + new URL(req.url, 'http://127.0.0.1').pathname);
  if (file !== root && !file.startsWith(root + path.sep)) return res.writeHead(404).end();
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404).end();
  const mime = {'.html':'text/html; charset=utf-8', '.js':'application/javascript',
    '.json':'application/json', '.css':'text/css', '.mjs':'application/javascript'};
  res.writeHead(200, {'Content-Type': mime[path.extname(file)] || 'application/octet-stream'});
  fs.createReadStream(file).pipe(res);
});
const copy = {
  es: {edit:'Editar rutina', select:'Elegir un comando de función',
    history:'Mostrar los comandos originales de Human Plus', search:'Buscar comandos de funciones',
    add:'Añadir comando seleccionado', custom:'Añadir comando personalizado',
    save:'Añadir y guardar comando personalizado', done:'Listo',
    backup:'Copia de seguridad del sitio', export:'Exportar copia de seguridad del sitio',
    confirm:'Confirmar la importación y combinar los datos'},
};
const rows = page => page.evaluate(() => window.ocfPrivateLibrary.store.readRoutine().rows);
const region = page => page.locator('[data-morning-routine]');
const cueText = page => region(page).locator('.routine-reading .routine-cue').allTextContents();
const ready = async page => {
  await page.waitForFunction(() => !!window.ocfPrivateLibrary?.store);
  await region(page).locator('.routine-reading li').first().waitFor();
};
async function selectLanguage(page, lang) {
  const summary = page.locator('#ocf-staging-language summary');
  if (await summary.count()) await summary.click();
  const form = page.locator('form[data-ocf-language-picker]');
  const route = lang === 'en-US' ? '/my-morning/' : '/' + lang.toLowerCase() + '/my-morning/';
  await form.locator('select').selectOption(lang);
  await Promise.all([page.waitForURL(url => url.pathname === route), form.locator('button').click()]);
  await ready(page);
  assert.equal(await page.evaluate(() => localStorage.getItem('ocf-site-language')), lang);
}
async function backup(page) {
  await page.locator('[data-preferences-open]').click();
  const detail = page.getByText(copy.es.backup, {exact:true});
  const parent = detail.locator('..');
  if (await parent.getAttribute('open') === null) await detail.click();
  return page.locator('.preferences-backup');
}
async function checkReading(page, lang, saved, personal, theme) {
  assert.deepEqual(await rows(page), saved);
  const cue = lang === 'en-US' ? reference.text : pack.rows[reference.id][lang].cue;
  assert.deepEqual(await cueText(page), [cue, personal]);
  assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
  if (lang !== 'en-US') {
    const details = region(page).locator('.routine-reading .routine-provenance').first();
    await details.locator('summary').click();
    const text = await details.innerText();
    assert(text.includes(pack.conventions[lang].label));
    assert(text.includes(pack.conventions[lang].originalLabel + ': ' + reference.text));
  }
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
}

(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const base = 'http://127.0.0.1:' + server.address().port;
  let browser;
  try {
    browser = await chromium.launch({headless:true, executablePath:process.env.CHROMIUM || chromium.executablePath()});
    for (const [width, theme] of [[390,'black'], [1280,'light']]) {
      const errors = [], remote = [];
      const context = async () => {
        const ctx = await browser.newContext({viewport:{width,height:900},locale:'en-US'});
        await ctx.addInitScript(value => localStorage.setItem('ocf-theme', value), theme);
        await ctx.route('**/*', route => {
          const url = new URL(route.request().url());
          if (url.origin === base) return route.continue();
          remote.push(url.href);
          return route.abort();
        });
        return ctx;
      };
      const ctx = await context();
      try {
        const page = await ctx.newPage();
        page.on('pageerror', error => errors.push(error.message));
        await page.goto(base + '/my-morning/');
        await ready(page);
        await selectLanguage(page, 'es');
        const r = region(page), x = copy.es;
        await r.getByText(x.edit,{exact:true}).click();
        const menu = r.getByRole('combobox',{name:x.select});
        const toggle = r.getByRole('checkbox',{name:x.history});
        const getMenu = () => menu.locator('option').allTextContents();
        assert.equal((await getMenu()).filter(text => text.includes(pack.conventions.es.label)).length, 0);
        await toggle.check();
        // All stable historical options, even if translated wording duplicates another.
        const expected = originals.rows.map(row => label(row.id, 'es')).sort();
        await menu.getByRole('option',{name:label(reference.id,'es'),exact:true}).waitFor({state:'attached'});
        assert.deepEqual((await getMenu()).filter(text => text.endsWith('(' + pack.conventions.es.label + ')')).sort(), expected);
        const search = r.getByRole('searchbox',{name:x.search});
        for (const query of [reference.title, pack.rows[reference.id].es.cue]) {
          await search.fill(query);
          const choice = menu.getByRole('option',{name:label(reference.id,'es'),exact:true});
          assert.equal(await choice.count(),1);
          await menu.selectOption(await choice.getAttribute('value'));
          assert((await r.locator('.routine-choice-info').innerText()).includes(reference.text));
        }
        await r.getByRole('button',{name:x.add,exact:true}).click();
        await page.waitForFunction(() => window.ocfPrivateLibrary.store.readRoutine().rows.length===1);
        assert.equal((await rows(page))[0].command, reference.id);
        assert.equal((await rows(page))[0].text, reference.text);
        assert.equal((await rows(page))[0].kind, 'hplus');
        const personal = 'Synthetic personal cue — Atención';
        await r.getByRole('button',{name:x.custom,exact:true}).first().click();
        await r.locator('.routine-custom-editor textarea').fill(personal);
        await r.getByRole('button',{name:x.save,exact:true}).click();
        await page.waitForFunction(() => window.ocfPrivateLibrary.store.readRoutine().rows.length===2);
        await r.getByRole('button',{name:x.done,exact:true}).click();
        const saved = await rows(page);
        await checkReading(page, 'es', saved, personal, theme);

        const section = await backup(page);
        const event = page.waitForEvent('download');
        await section.getByRole('button',{name:x.export,exact:true}).click();
        const bytes = fs.readFileSync(await (await event).path());
        const dto = JSON.parse(bytes).sections.library;
        assert.equal(dto.schema, 5);
        assert.deepEqual(dto.routine, saved);
        await page.reload();
        await ready(page);
        await selectLanguage(page,'pt-BR');
        await checkReading(page,'pt-BR',saved,personal,theme);
        await selectLanguage(page,'en-US');
        await checkReading(page,'en-US',saved,personal,theme);

        const clean = await context();
        try {
          const guest = await clean.newPage();
          guest.on('pageerror', error => errors.push(error.message));
          await guest.goto(base + '/my-morning/');
          await ready(guest);
          await selectLanguage(guest, 'es');
          const target = await backup(guest);
          await target.locator('input[type=file]').setInputFiles({
            name:'synthetic-historical.json', mimeType:'application/json', buffer:bytes,
          });
          await target.getByRole('button',{name:x.confirm,exact:true}).click();
          await guest.waitForFunction(expected => JSON.stringify(window.ocfPrivateLibrary.store.readRoutine().rows)===JSON.stringify(expected), saved);
          await guest.reload();
          await ready(guest);
          await selectLanguage(guest,'pt-BR');
          await checkReading(guest,'pt-BR',saved,personal,theme);
          await selectLanguage(guest,'en-US');
          await checkReading(guest,'en-US',saved,personal,theme);
        } finally { await clean.close(); }

        assert.deepEqual(errors,[]);
        assert.equal(remote.filter(url => /historical-human-plus-cues|\.(?:mp3|flac)(?:[?#]|$)/i.test(url)).length,0);
        console.log(width + ': all 65 localized labels, canonical original cue, locale roundtrip and actual synthetic backup restore verified');
      } finally { await ctx.close(); }
    }
  } finally {
    if(browser) await browser.close();
    server.closeAllConnections();
    await new Promise(resolve => server.close(resolve));
  }
})().catch(error => { console.error(error); process.exitCode=1; });
