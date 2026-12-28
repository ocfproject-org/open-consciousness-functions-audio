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
    for(const [locale,width] of [['fr-FR',320],['fr-CA',390],['fr-FR',1280]]){
      const ctx=await context(locale,width);
      const p=await ctx.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
      await go(p,route);await p.waitForURL(home+'fr/'+route);
      assert.deepEqual(await p.evaluate(()=>navigator.languages),[locale]);
      assert.equal(await p.locator('html').getAttribute('lang'),'fr');
      assert.equal(await p.locator('html').getAttribute('data-theme'),'black');
      assert.equal(await p.locator('main h1').textContent(),'Confort');
      await p.locator('#behavior').waitFor();
      await open(p);
      const rect=await p.locator(picker+' .ocf-language-panel').boundingBox();
      assert(rect&&rect.x>=-1&&rect.x+rect.width<=width+1,JSON.stringify({width,rect}));
      assert.equal(await p.locator(picker+' select').inputValue(),'auto');
      assert.equal(await p.locator(picker+' summary').getAttribute('aria-label'),'Langue');
      await choose(p,'es');await p.waitForURL(home+'es/'+route);
      await choose(p,'en-US');await p.waitForURL(home+route);
      await p.reload();assert.equal(p.url(),home+route);
      await choose(p,'auto');await p.waitForURL(home+'fr/'+route);
      assert.equal(await p.evaluate(()=>localStorage.getItem('ocf-site-language')),null);
      assert.equal(await p.locator('html').getAttribute('data-theme'),'black');
      await p.getByText('Lire le texte complet de la séance',{exact:true}).click();
      assert(await p.locator('#guion-fr [data-prompt-key]').count()>30);
      assert.ok((await p.locator('audio[data-session-locale]').evaluateAll(nodes=>nodes.map(n=>n.dataset.sessionLocale))).every(t=>t==='en-US'));
      console.log(locale+' '+width+'px: regional selection, same guide/query/anchor, theme, persisted manual/auto, untimed French script and original English audio metadata; runtime errors: '+JSON.stringify(errors));
      assert.deepEqual(errors,[]);
      await ctx.close();
    }
    for(const [locale,suffix] of [['de-DE',''],['en-US',''],['pt-PT',''],['pt-BR','pt-br/'],['es-MX','es/']]){
      const ctx=await context(locale);
      const p=await ctx.newPage();await go(p,'');await p.waitForURL(home+suffix);
      await go(p,'fr/');await p.waitForURL(home+'fr/');
      await ctx.close();
    }
    const nojs=await context('de-DE',390,false);
    const p=await nojs.newPage();await go(p,'fr/functions/OCF-BOD-003/');
    const links=await p.locator(picker+' noscript a').evaluateAll(a=>a.map(n=>[n.lang,n.getAttribute('href')]));
    assert.deepEqual(links,[['en-US',mount+'functions/OCF-BOD-003/'],['es',mount+'es/functions/OCF-BOD-003/'],['pt-BR',mount+'pt-br/functions/OCF-BOD-003/'],['fr',mount+'fr/functions/OCF-BOD-003/']]);
    await nojs.close();
    console.log('Original regional rules, unsupported/default fallback, explicit French and no-JS equivalents passed.');
    // Compare the readable address and actual local Reveal link without
    // navigating to mailto, across every admitted public locale.
    const canonicalMailbox='feedback@ocfproject.org';
    for(const [locale,prefix] of [['en-US',''],['es-MX','es/'],['pt-BR','pt-br/'],['fr-CA','fr/']]){
      const fallback=await context(locale,390,false);
      try{
        const p=await fallback.newPage();
        await p.goto(home+prefix+'get-involved/#feedback');
        const readable=await p.locator('#feedback .feedback-address').innerText();
        assert.equal(readable.replace(/\[at\]/g,'@').replace(/\[dot\]/g,'.').replace(/\s+/g,''),canonicalMailbox);
        assert.equal(await p.locator('#feedback [href^="mailto:"]').count(),0);
      }finally{await fallback.close();}
      const revealed=await context(locale);
      try{
        const p=await revealed.newPage();
        await p.goto(home+prefix+'get-involved/#feedback');
        assert.equal(await p.locator('#feedback [href^="mailto:"]').count(),0);
        await p.locator('#feedback [data-feedback-reveal]').click();
        const address=p.locator('#feedback [data-feedback-result] a');
        assert.equal(await address.getAttribute('href'),'mailto:'+canonicalMailbox);
        assert.equal(await address.innerText(),canonicalMailbox);
      }finally{await revealed.close();}
    }
    console.log('Four-language readable feedback and revealed mailto addresses match; no mail sent.');
    const ctx=await context('fr-CA');
    const page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
    for(const path of ['fr/','fr/functions/','fr/downloads/','fr/learn/','fr/listening/','fr/native-apps/','fr/preparation-learning/','fr/affirmations/','fr/my-morning/']){
      await page.goto(home+path);assert.equal(await page.locator('html').getAttribute('lang'),'fr');
      console.log('French route: '+path+' '+await page.locator('main h1').first().textContent());
    }
    await page.locator('[data-morning-routine] .routine-reading li').first().waitFor({timeout:10000});
    const region=page.locator('[data-morning-routine]'),store=()=>page.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine());
    await region.locator('.routine-editor > summary').click();
    const select=region.locator('select').first(),search=region.locator('input[type=search]').first();
    const current=select.locator('option').filter({hasText:/Confort.*Active le confort/}).first();
    await current.waitFor({state:"attached"});assert.match(await current.textContent(),/Confort.*Active le confort/);await select.selectOption({label:await current.textContent()});
    await region.getByRole('button',{name:'Ajouter la consigne sélectionnée'}).click();
    await page.waitForFunction(()=>window.ocfPrivateLibrary.store.readRoutine().rows.length===1);
    const currentRow=(await store()).rows[0];
    assert.equal(currentRow.guide.locale,'fr');assert.equal(currentRow.command,'OCF-CMD-BOD-003-PRIMARY');
    await region.locator('input[type=checkbox]').check();await search.fill('Attention');
    const historical=select.locator('option').filter({hasText:/Attention.*Active : la concentration/}).first();
    await historical.waitFor({state:"attached"});assert.match(await historical.textContent(),/Attention.*Active : la concentration/);await select.selectOption({label:await historical.textContent()});
    await region.getByRole('button',{name:'Ajouter la consigne sélectionnée'}).click();
    await page.waitForFunction(()=>window.ocfPrivateLibrary.store.readRoutine().rows.length===2);
    const saved=(await store()).rows;assert.equal(saved[1].text,'Plus Focus');assert.equal(saved[1].kind,'hplus');
    await page.reload();await page.locator('[data-morning-routine] .routine-reading li').first().waitFor();
    assert.deepEqual((await store()).rows,saved);
    assert.match(await page.locator('.routine-reading').innerText(),/Active : la concentration/);
    await page.goto(home+'fr/affirmations/');
    await page.locator('[data-affirmation-controls]').waitFor();
    const count=await page.evaluate(()=>window.ocfAffirmationsData.lines.length);assert.equal(count,783);
    assert.equal(await page.locator('html').getAttribute('lang'),'fr');
    assert.deepEqual(errors,[]);
    if (process.env.OCF_TEST_FRENCH_INSTALLERS === '1') {
      const installerPlan=require('../docs/localization/native-apps-download-overlay.json');
      const prefix={'en-US':'',es:'es/','pt-BR':'pt-br/',fr:'fr/'};
      const release='https://github.com/ocfproject-org/ocf-app/releases/download/';
      const expected=Object.values(installerPlan.sections['en-US']).flatMap(text=>
        Array.from(text.matchAll(/\[[^\]]+\]\(([^)]+)\)/g),m=>m[1]))
        .filter(url=>url.startsWith(release)).sort();
      assert.equal(expected.length,12);
      const pins=require('../docs/localization/native-apps-release-pins.json');
      const ordinary=(slot,suffix,checksum)=>{
        const version=pins[slot],name='ocf-preview_0.1.0-alpha.'+version+suffix;
        const directory=release+'v0.1.0-alpha.'+version+'/';
        return [directory+name,directory+(checksum||name+'.sha256')];
      };
      const ipaVersion=pins['iphone-ipa'];
      const ipaName='ocf-v0.1.0-alpha.'+ipaVersion+'-iphone-arm64-personal-signing.ipa';
      const ipa=release+'v0.1.0-alpha.'+ipaVersion+'/'+ipaName;
      const pinned=[
        ...ordinary('android-arm64','_android_arm64.apk'),
        ...ordinary('android-x64','_android_x64.apk'),
        ...ordinary('linux-deb','_linux_amd64.deb','SHA256SUMS-linux.txt'),
        ...ordinary('windows-setup','_windows-x64-setup.exe'),
        ...ordinary('windows-zip','_windows-x64.zip','SHA256SUMS-windows.txt'),
        ipa,ipa+'.sha256'
      ].sort();
      assert.deepEqual(expected,pinned);
      for(const width of [375,1280]){
        const c=await context('en-US',width),p=await c.newPage(),errs=[];
        p.on('pageerror',e=>errs.push(e.message));
        await p.goto(home+'native-apps/');
        for(const lang of ['en-US','es','pt-BR','fr','en-US']){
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
          assert.equal(actual.filter(url=>url==='https://github.com/ocfproject-org/ocf-app-labs/releases').length,1);
          const text=await article.innerText();
          assert.ok(text.includes('Stillwater 3D') && text.includes('Energy Bar'));
          const names={'en-US':'Visualizer',es:'Visualizador','pt-BR':'Visualizador',fr:'Visualiseur'};
          const expectedCopy={
            'en-US':['optional visuals to audio in OCF','The Windows download does not include the Visualizer.'],
            es:['efectos visuales opcionales al audio de OCF','La descarga para Windows no incluye el visualizador.'],
            'pt-BR':['efeitos visuais opcionais ao áudio do OCF','O download para Windows não inclui o visualizador.'],
            fr:['effets visuels facultatifs à l’audio d’OCF','Le téléchargement Windows n’inclut pas le visualiseur.']
          };
          const emphasized=await article.locator('strong').allTextContents();
          assert.equal(emphasized.filter(value=>value===names[lang]).length,2,lang);
          assert.equal(text.split(expectedCopy[lang][0]).length-1,2,lang);
          assert.ok(text.replace(/\s+/g,' ').includes(expectedCopy[lang][1]),lang);
          assert.equal(text.split('Original MilkDrop').length-1,2,lang);
          assert.ok(!/Eyes Open/i.test(text) && text.includes('TestFlight'),lang);
          assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'installer page overflow: '+lang);
        }
        assert.deepEqual(errs,[]);await c.close();
      }
      console.log('Exact pinned installer/checksum destinations, unchanged Apple/Play links, theme and actual four-language route switching passed at 375 and 1280px. No downloads requested.');
    }
    if (process.env.OCF_TEST_PRACTICE_BACKUP === '1') {
      const publicCard=page.locator('.affirmation-card[data-affirmation-id]').first();
      await publicCard.waitFor();
      const id=await publicCard.getAttribute('data-affirmation-id');
      const translations=await page.evaluate(()=>window.ocfStagedFrenchAffirmations.lines);
      const canonical=await page.evaluate(()=>window.ocfAffirmationsData.lines);
      assert.equal(translations.length,783);
      assert.deepEqual(translations.map(r=>r.id),canonical.map(r=>r.id));
      const frenchText=translations.find(r=>r.id===id).text;
      const englishText=canonical.find(r=>r.id===id).text;
      assert.equal(await publicCard.locator('.affirmation-text').innerText(),frenchText);
      await publicCard.locator('[data-action=favorite]').click();
      await page.waitForFunction(id=>window.ocfPrivateLibrary.store.readAffirmations().favorites.includes(id),id);
      await page.goto(home+'fr/my-morning/');
      await page.locator('.morning-affirmation .affirmation-text').getByText(frenchText,{exact:true}).waitFor();
      await page.locator('[data-preferences-open]').click();
      await page.getByText('Sauvegarde du site',{exact:true}).click();
      const backup=page.locator('.preferences-backup');
      const dl=page.waitForEvent('download');
      await backup.getByRole('button',{name:'Exporter la sauvegarde du site',exact:true}).click();
      const bytes=fs.readFileSync(await (await dl).path());
      const payload=JSON.parse(bytes);
      assert.deepEqual(payload.sections.library.affirmations.favorites,[id]);
      const fresh=await context('fr-CA');
      const guest=await fresh.newPage();
      await guest.goto(home+'fr/my-morning/');
      await guest.locator('[data-affirmation-controls]').waitFor();
      await guest.locator('[data-preferences-open]').click();
      await guest.getByText('Sauvegarde du site',{exact:true}).click();
      const restore=guest.locator('.preferences-backup'),input=restore.locator('input[type=file]');
      await input.setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{')});
      await restore.getByText('Sauvegarde non prise en charge ou endommagée : JSON non valide.',{exact:true}).waitFor();
      assert.deepEqual(await guest.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine().rows),[]);
      await input.setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:bytes});
      const confirm=restore.getByRole('button',{name:'Confirmer l’importation et la fusion',exact:true});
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
      console.log('All 783 public affirmation IDs preserved; actual French favorite and Morning backup export/restore, malformed rejection and English display verified.');
    }
    await ctx.close();
    console.log('French Morning current snapshot, original historical stored wording, localized displayed reading/reload, and affirmation dataset passed.');
    if (process.env.OCF_TEST_DYNAMIC_DIRECTORIES === '1') {
      const c=await context('fr-FR'); const p=await c.newPage(); const errs=[];
      p.on('pageerror',e=>errs.push(e.message));
      await p.goto(home+'fr/functions/');
      const search=p.locator('#search');
      await search.waitFor();
      await p.waitForFunction(()=>!document.querySelector('#search').disabled);
      await search.fill('sommeil facile');
      const card=p.locator('#catalog-results .session-card[data-function-id="OCF-SLP-005"]').first();
      await card.waitFor();
      assert.match(await card.locator('h3').innerText(),/Sommeil facile/);
      assert.match(await p.locator('#release-count').innerText(),/enregistrements/);
      const link=card.locator('h3 a');assert.match(await link.getAttribute('href'),/OCF-SLP-005/);
      await p.goto(home+'fr/downloads/');
      await p.locator('#download-search').fill('sommeil facile');
      const download=p.locator('[data-download-card][data-function-id="OCF-SLP-005"]:visible').first();
      await download.waitFor();assert.match(await download.locator('h2').innerText(),/Sommeil facile/);
      assert.match(await p.locator('#download-count').innerText(),/sur .*séances/);
      await p.goto(home+'fr/quick-reference/');
      await p.locator('[data-reference-search]').fill('sommeil facile');
      const result=p.locator('[data-reference-row]:visible').filter({hasText:'Sommeil facile'}).first();
      await result.waitFor();assert.match(await p.locator('[data-reference-count]').innerText(),/fonctions?/);
      await p.goto(home+'fr/function-chains/');
      await p.locator('#chain-count').waitFor();assert.match(await p.locator('#chain-count').innerText(),/sur .*chaînes/);
      await p.goto(home+'fr/learn/faq/');
      await p.locator('[data-learn-status]').waitFor();assert.match(await p.locator('[data-learn-status]').innerText(),/entrées?/);
      assert.deepEqual(errs,[]);await c.close();
      console.log('Actual French Browse, Downloads and Quick Reference search plus Learn, chains and dynamic counts passed.');
    }
    if (process.env.OCF_TEST_PREPARATION_MAP === '1') {
      const routes = [['es','guion-es'],['pt-br','preparacao-roteiro-pt-br'],['fr','guion-fr']];
      const lang = {'es':'es','pt-br':'pt-BR','fr':'fr','':'en-US'};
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
      console.log('All nine Preparation transcript locale-switch routes preserved matching visible anchors or English Listen fallback.');
    }
    if (process.env.OCF_TEST_SMART_PREFERENCES === '1') {
      const c=await context('fr-FR',390,true,true); const p=await c.newPage(); const errs=[];
      p.on('pageerror',e=>errs.push(e.message));
      await p.goto(home+'fr/listening/');
      await p.locator('[data-preferences-open]').click();
      const preferences=p.locator('[data-local-smart-preferences]');
      await preferences.getByText('Réglages Smart Play',{exact:true}).click();
      await preferences.getByLabel('Guidage par défaut',{exact:true}).selectOption('advanced');
      await preferences.getByLabel('Relaxation',{exact:true}).selectOption('short');
      await preferences.getByRole('button',{name:'Enregistrer les réglages Smart Play par défaut'}).click();
      await preferences.getByText(/Réglages par défaut enregistrés/).waitFor();
      assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('ocf.smart-play.preferences.v1'))),{mode:'advanced',choices:{relaxation:'short'}});
      await p.goto(home+'listening/?ocf-lang=en-US');
      await p.locator('[data-preferences-open]').click();
      const en=p.locator('[data-local-smart-preferences]');
      await en.getByText('Smart Play settings',{exact:true}).click();
      assert.equal(await en.getByLabel('Relaxation',{exact:true}).inputValue(),'short');
      assert.deepEqual(errs,[]);
      await c.close();
      console.log('French Smart Play default settings saved and read unchanged by English. No media requested.');
    }
  }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
