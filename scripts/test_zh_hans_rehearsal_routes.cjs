// Private stage browser journeys. Never pull remote media or submit data.
'use strict';
const fs=require('node:fs'),http=require('node:http'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
const stage=path.resolve(process.argv[2]);
const mount=process.env.OCF_TEST_SITE_MOUNT||'/ocf-website-staging/';
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.json':'application/json','.txt':'text/plain; charset=utf-8'};
const server=http.createServer((req,res)=>{
  const url=new URL(req.url,'http://127.0.0.1');
  if(!url.pathname.startsWith(mount))return res.writeHead(404).end();
  let file=path.resolve(stage,decodeURIComponent(url.pathname.slice(mount.length)));
  if(file!==stage&&!file.startsWith(stage+path.sep))return res.writeHead(404).end();
  if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
  if(!fs.existsSync(file)||!fs.statSync(file).isFile())return res.writeHead(404).end();
  if(/\.(?:mp3|flac|wav|ogg|m4a|mp4|webm)$/i.test(file))return res.writeHead(403).end();
  res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream','Cache-Control':'no-store'});
  fs.createReadStream(file).pipe(res);
});
(async()=>{
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const home='http://127.0.0.1:'+server.address().port+mount;
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||chromium.executablePath(),
    args:['--mute-audio','--disable-background-networking','--no-sandbox','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
  const context=async(locale,width=390,js=true,workers=false)=>{
    const ctx=await browser.newContext({locale,viewport:{width,height:900},javaScriptEnabled:js,serviceWorkers:workers?'allow':'block'});
    await ctx.route('**/*',r=>{
      const req=r.request(),url=req.url();
      return url.startsWith(home)&&req.resourceType()!=='media'&&!/\.(mp3|flac|wav|mp4)(?:\?|$)/i.test(url)?r.continue():r.abort();
    });
    if(js)await ctx.addInitScript(({locale})=>{
      Object.defineProperty(navigator,'languages',{get:()=>[locale]});
      Object.defineProperty(navigator,'language',{get:()=>locale});
      if(!sessionStorage.getItem('setup')){localStorage.setItem('ocf-theme','black');sessionStorage.setItem('setup','1');}
    },{locale});
    return ctx;
  };
  const go=async(p,route)=>p.goto(home+route,{waitUntil:'commit'}).catch(e=>{if(!String(e).includes('ERR_ABORTED'))throw e;});
  const picker='header.site-header > #ocf-staging-language';
  const open=async p=>{const detail=p.locator(picker+' details');if(await detail.getAttribute('open')===null)await detail.locator('summary').click();};
  const choose=async(p,id)=>{await open(p);await p.locator(picker+' select').selectOption(id);await p.locator(picker+' button').click();};
  const route='functions/OCF-BOD-003/?edition=0.3.0#behavior';
  try{
    for(const [locale,width] of [['zh-CN',320],['zh-SG',390],['zh-Hans',1280]]){
      const ctx=await context(locale,width);
      const p=await ctx.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
      await go(p,route);await p.waitForURL(home+'zh-hans/'+route);
      assert.deepEqual(await p.evaluate(()=>navigator.languages),[locale]);
      assert.equal(await p.locator('html').getAttribute('lang'),'zh-Hans');
      assert.equal(await p.locator('html').getAttribute('data-theme'),'black');
      assert.equal(await p.locator('main h1').textContent(),'舒适');
      await p.locator('#behavior').waitFor();
      await open(p);
      const rect=await p.locator(picker+' .ocf-language-panel').boundingBox();
      assert(rect&&rect.x>=-1&&rect.x+rect.width<=width+1,JSON.stringify({width,rect}));
      assert.equal(await p.locator(picker+' select').inputValue(),'auto');
      assert.equal(await p.locator(picker+' summary').getAttribute('aria-label'),'语言');
      await choose(p,'es');await p.waitForURL(home+'es/'+route);
      await choose(p,'en-US');await p.waitForURL(home+route);
      await p.reload();assert.equal(p.url(),home+route);
      await choose(p,'auto');await p.waitForURL(home+'zh-hans/'+route);
      assert.equal(await p.evaluate(()=>localStorage.getItem('ocf-site-language')),null);
      assert.equal(await p.locator('html').getAttribute('data-theme'),'black');
      await p.getByText('阅读完整练习文字',{exact:true}).click();
      assert(await p.locator('#guion-zh-hans [data-prompt-key]').count()>30);
      assert.ok((await p.locator('#guion-zh-hans .transcript-source').getAttribute('href')).includes('/'+process.env.ZH_CORE_REVISION+'/'));
      assert.ok((await p.locator('audio[data-session-locale]').evaluateAll(nodes=>nodes.map(n=>n.dataset.sessionLocale))).every(t=>t==='en-US'));
      console.log(locale+' '+width+'px: regional selection, same guide/query/anchor, theme, persisted manual/auto, untimed Simplified Chinese script and original English audio metadata; runtime errors: '+JSON.stringify(errors));
      assert.deepEqual(errors,[]);
      await ctx.close();
    }
    for(const [locale,suffix] of [['de-DE',''],['en-US',''],['pt-PT',''],['pt-BR','pt-br/'],['es-MX','es/'],['fr-FR','fr/'],['zh-TW',''],['zh-Hant',''],['zh-HK','']]){
      const ctx=await context(locale);
      const p=await ctx.newPage();await go(p,'');await p.waitForURL(home+suffix);
      await go(p,'zh-hans/');await p.waitForURL(home+'zh-hans/');
      await ctx.close();
    }
    const nojs=await context('de-DE',390,false);
    const p=await nojs.newPage();await go(p,'zh-hans/functions/OCF-BOD-003/');
    const links=await p.locator(picker+' noscript a').evaluateAll(a=>a.map(n=>[n.lang,n.getAttribute('href')]));
    assert.deepEqual(links,[['en-US',mount+'functions/OCF-BOD-003/'],['es',mount+'es/functions/OCF-BOD-003/'],['pt-BR',mount+'pt-br/functions/OCF-BOD-003/'],['fr',mount+'fr/functions/OCF-BOD-003/'],['zh-Hans',mount+'zh-hans/functions/OCF-BOD-003/']]);
    await nojs.close();
    console.log('Original regional rules, unsupported/default fallback, explicit Simplified Chinese and no-JS equivalents passed.');
    const ctx=await context('zh-CN');
    const page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
    for(const path of ['zh-hans/','zh-hans/functions/','zh-hans/downloads/','zh-hans/learn/','zh-hans/listening/','zh-hans/native-apps/','zh-hans/preparation-learning/','zh-hans/affirmations/','zh-hans/my-morning/']){
      await page.goto(home+path);assert.equal(await page.locator('html').getAttribute('lang'),'zh-Hans');
      console.log('Chinese route: '+path+' '+await page.locator('main h1').first().textContent());
    }
    await page.locator('[data-morning-routine] .routine-reading li').first().waitFor({timeout:10000});
    const region=page.locator('[data-morning-routine]'),store=()=>page.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine());
    await region.locator('.routine-editor > summary').click();
    const select=region.locator('select').first(),search=region.locator('input[type=search]').first();
    const current=select.locator('option').filter({hasText:/舒适.*启动舒适/}).first();
    await current.waitFor({state:"attached"});assert.match(await current.textContent(),/舒适.*启动舒适/);await select.selectOption({label:await current.textContent()});
    await region.getByRole('button',{name:'添加所选提示语'}).click();
    await page.waitForFunction(()=>window.ocfPrivateLibrary.store.readRoutine().rows.length===1);
    const currentRow=(await store()).rows[0];
    assert.equal(currentRow.guide.locale,'zh-Hans');assert.equal(currentRow.guide.commit,process.env.ZH_CORE_REVISION);assert.equal(currentRow.command,'OCF-CMD-BOD-003-PRIMARY');
    await region.locator('input[type=checkbox]').check();await search.fill('注意力');
    const historical=select.locator('option').filter({hasText:/注意力.*启动专注/}).first();
    await historical.waitFor({state:"attached"});assert.match(await historical.textContent(),/注意力.*启动专注/);await select.selectOption({label:await historical.textContent()});
    await region.getByRole('button',{name:'添加所选提示语'}).click();
    await page.waitForFunction(()=>window.ocfPrivateLibrary.store.readRoutine().rows.length===2);
    const saved=(await store()).rows;assert.equal(saved[1].text,'Plus Focus');assert.equal(saved[1].kind,'hplus');
    await page.reload();await page.locator('[data-morning-routine] .routine-reading li').first().waitFor();
    assert.deepEqual((await store()).rows,saved);
    assert.match(await page.locator('.routine-reading').innerText(),/启动专注/);
    await page.goto(home+'zh-hans/affirmations/');
    await page.locator('[data-affirmation-controls]').waitFor();
    const count=await page.evaluate(()=>window.ocfAffirmationsData.lines.length);assert.equal(count,783);
    assert.equal(await page.locator('html').getAttribute('lang'),'zh-Hans');
    assert.deepEqual(errors,[]);
    if (process.env.OCF_TEST_ZH_HANS_INSTALLERS === '1') {
      const installerPlan=require('../docs/localization/native-apps-download-overlay.json');
      const prefix={'en-US':'',es:'es/','pt-BR':'pt-br/',fr:'fr/','zh-Hans':'zh-hans/'};
      const release='https://github.com/ocfproject-org/ocf-app/releases/download/';
      const expected=Object.values(installerPlan.sections['en-US']).flatMap(text=>
        Array.from(text.matchAll(/\[[^\]]+\]\(([^)]+)\)/g),m=>m[1]))
        .filter(url=>url.startsWith(release)).sort();
      assert.equal(expected.length,12);
      const current=expected.filter(url=>!url.includes('/v0.1.0-alpha.246/'));
      assert.equal(current.length,10);assert.equal(new Set(current.map(url=>url.match(/\/v0\.1\.0-alpha\.\d+\//)?.[0])).size,1);
      assert.equal(expected.filter(url=>url.includes('/v0.1.0-alpha.246/')).length,2);
      for(const width of [375,1280]){
        const c=await context('en-US',width),p=await c.newPage(),errs=[];
        p.on('pageerror',e=>errs.push(e.message));
        await p.goto(home+'native-apps/');
        for(const lang of ['en-US','es','pt-BR','fr','zh-Hans','en-US']){
          if(await p.locator('html').getAttribute('lang')!==lang){
            await choose(p,lang);await p.waitForURL(home+prefix[lang]+'native-apps/');
          }
          assert.equal(await p.locator('html').getAttribute('lang'),lang);
          assert.equal(await p.locator('html').getAttribute('data-theme'),'black');
          const article=p.locator('main article.docs-content');
          const actual=await article.locator('a').evaluateAll(nodes=>nodes.map(a=>a.getAttribute('href')));
          assert.deepEqual(actual.filter(url=>url.startsWith(release)).sort(),expected,lang);
          assert.equal(actual.filter(url=>url==='https://play.google.com/apps/testing/org.ocfproject.ocf').length,1);
          assert.equal(actual.filter(url=>url==='https://docs.sidestore.io/docs/installation').length,1);
          assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'installer page overflow: '+lang);
        }
        assert.deepEqual(errs,[]);await c.close();
      }
      console.log('Exact proposed Alpha.288 installer/checksum destinations, unchanged Apple/Play links, theme and actual five-language route switching passed at 375 and 1280px. No downloads requested.');
    }
    if (process.env.OCF_TEST_PRACTICE_BACKUP === '1') {
      const publicCard=page.locator('.affirmation-card[data-affirmation-id]').first();
      await publicCard.waitFor();
      const id=await publicCard.getAttribute('data-affirmation-id');
      const translations=await page.evaluate(()=>window.ocfStagedSimplifiedChineseAffirmations.lines);
      const canonical=await page.evaluate(()=>window.ocfAffirmationsData.lines);
      assert.equal(translations.length,783);
      assert.deepEqual(translations.map(r=>r.id),canonical.map(r=>r.id));
      const frenchText=translations.find(r=>r.id===id).text;
      const englishText=canonical.find(r=>r.id===id).text;
      assert.equal(await publicCard.locator('.affirmation-text').innerText(),frenchText);
      await publicCard.locator('[data-action=favorite]').click();
      await page.waitForFunction(id=>window.ocfPrivateLibrary.store.readAffirmations().favorites.includes(id),id);
      await page.goto(home+'zh-hans/my-morning/');
      await page.locator('.morning-affirmation .affirmation-text').getByText(frenchText,{exact:true}).waitFor();
      await page.locator('[data-preferences-open]').click();
      await page.getByText('网站备份',{exact:true}).click();
      const backup=page.locator('.preferences-backup');
      const dl=page.waitForEvent('download');
      await backup.getByRole('button',{name:'导出网站备份',exact:true}).click();
      const bytes=fs.readFileSync(await (await dl).path());
      const payload=JSON.parse(bytes);
      assert.deepEqual(payload.sections.library.affirmations.favorites,[id]);
      const fresh=await context('zh-CN');
      const guest=await fresh.newPage();
      await guest.goto(home+'zh-hans/my-morning/');
      await guest.locator('[data-affirmation-controls]').waitFor();
      await guest.locator('[data-preferences-open]').click();
      await guest.getByText('网站备份',{exact:true}).click();
      const restore=guest.locator('.preferences-backup'),input=restore.locator('input[type=file]');
      await input.setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{')});
      await restore.getByText('不支持或已损坏的备份：JSON 无效。',{exact:true}).waitFor();
      assert.deepEqual(await guest.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine().rows),[]);
      await input.setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:bytes});
      const confirm=restore.getByRole('button',{name:'确认导入并合并',exact:true});
      await confirm.click();
      // Favorites and routines persist in distinct asynchronous sections;
      // assert both only after the actual import transaction terminates.
      await confirm.waitFor({state:'detached'});
      await guest.waitForFunction(id=>window.ocfPrivateLibrary.store.readAffirmations().favorites.includes(id),id);
      assert.deepEqual(await guest.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine().rows),saved);
      await guest.evaluate(()=>localStorage.setItem('ocf-site-language','en-US'));
      await guest.goto(home+'my-morning/');
      await guest.locator('.morning-affirmation .affirmation-text').getByText(englishText,{exact:true}).waitFor();
      assert.deepEqual(await guest.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine().rows),saved);
      await fresh.close();
      console.log('All 783 public affirmation IDs preserved; actual Simplified Chinese favorite and Morning backup export/restore, malformed rejection and English display verified.');
    }
    await ctx.close();
    console.log('Chinese Morning current snapshot, original historical stored wording, localized displayed reading/reload, and affirmation dataset passed.');
    if (process.env.OCF_TEST_DYNAMIC_DIRECTORIES === '1') {
      const c=await context('zh-CN'); const p=await c.newPage(); const errs=[];
      p.on('pageerror',e=>errs.push(e.message));
      await p.goto(home+'zh-hans/functions/');
      const search=p.locator('#search');
      await search.waitFor();
      await p.waitForFunction(()=>!document.querySelector('#search').disabled);
      await search.fill('轻松入睡');
      const card=p.locator('#catalog-results .session-card[data-function-id="OCF-SLP-005"]').first();
      await card.waitFor();
      assert.match(await card.locator('h3').innerText(),/轻松入睡/);
      assert.match(await p.locator('#release-count').innerText(),/录音/);
      const link=card.locator('h3 a');assert.match(await link.getAttribute('href'),/OCF-SLP-005/);
      await p.goto(home+'zh-hans/downloads/');
      await p.locator('#download-search').fill('轻松入睡');
      const download=p.locator('[data-download-card][data-function-id="OCF-SLP-005"]:visible').first();
      await download.waitFor();assert.match(await download.locator('h2').innerText(),/轻松入睡/);
      assert.match(await p.locator('#download-count').innerText(),/练习/);
      await p.goto(home+'zh-hans/quick-reference/');
      await p.locator('[data-reference-search]').fill('轻松入睡');
      const result=p.locator('[data-reference-row]:visible').filter({hasText:'轻松入睡'}).first();
      await result.waitFor();assert.match(await p.locator('[data-reference-count]').innerText(),/功能/);
      await p.goto(home+'zh-hans/function-chains/');
      await p.locator('#chain-count').waitFor();assert.match(await p.locator('#chain-count').innerText(),/组合/);
      await p.goto(home+'zh-hans/learn/faq/');
      await p.locator('[data-learn-status]').waitFor();assert.match(await p.locator('[data-learn-status]').innerText(),/条目/);
      assert.deepEqual(errs,[]);await c.close();
      console.log('Actual Simplified Chinese Browse, Downloads and Quick Reference search plus Learn, chains and dynamic counts passed.');
    }
    if (process.env.OCF_TEST_PREPARATION_MAP === '1') {
      const routes = [['es','guion-es'],['pt-br','preparacao-roteiro-pt-br'],['fr','guion-fr'],['zh-hans','guion-zh-hans']];
      const lang = {'es':'es','pt-br':'pt-BR','fr':'fr','zh-hans':'zh-Hans','':'en-US'};
      for (const [source,anchor] of routes) for (const target of [...routes.map(r=>r[0]),'']) {
        if (target===source) continue;
        const c=await context('de-DE'); const p=await c.newPage();
        const sourceUrl=home+source+'/preparation-learning/?section-test=1';
        await p.goto(sourceUrl);await p.evaluate(hash=>location.hash=hash,anchor);
        assert.equal(await p.locator('#'+anchor).count(),1);
        await p.locator(picker+' summary').click();
        await p.locator(picker+' select').selectOption(lang[target]);
        await p.locator(picker+' button').click();
        const expectedHash=target?routes.find(r=>r[0]===target)[1]:'listen';
        await p.waitForURL(home+(target?target+'/':'')+'preparation-learning/?section-test=1#'+expectedHash);
        assert.equal(await p.locator('#'+expectedHash).count(),1);
        await c.close();
      }
      console.log('All sixteen Preparation transcript locale-switch routes preserved matching visible anchors or English Listen fallback.');
    }
    if (process.env.OCF_TEST_SMART_PREFERENCES === '1') {
      const c=await context('zh-CN',390,true,true); const p=await c.newPage(); const errs=[];
      p.on('pageerror',e=>errs.push(e.message));
      await p.goto(home+'zh-hans/listening/');
      await p.locator('[data-preferences-open]').click();
      const preferences=p.locator('[data-local-smart-preferences]');
      await preferences.getByText('智能播放设置',{exact:true}).click();
      await preferences.getByLabel('默认引导',{exact:true}).selectOption('advanced');
      await preferences.getByLabel('放松',{exact:true}).selectOption('short');
      await preferences.getByRole('button',{name:'保存智能播放默认设置'}).click();
      await preferences.getByText(/默认设置已保存/).waitFor();
      assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('ocf.smart-play.preferences.v1'))),{mode:'advanced',choices:{relaxation:'short'}});
      await p.goto(home+'listening/?ocf-lang=en-US');
      await p.locator('[data-preferences-open]').click();
      const en=p.locator('[data-local-smart-preferences]');
      await en.getByText('Smart Play settings',{exact:true}).click();
      assert.equal(await en.getByLabel('Relaxation',{exact:true}).inputValue(),'short');
      assert.deepEqual(errs,[]);
      await c.close();
      console.log('Chinese Smart Play default settings saved and read unchanged by English. No media requested.');
    }
  }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
