// SPDX-License-Identifier: Apache-2.0
// No-deploy regression for actual staged or composed practice routes.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const http=require('node:http');
const path=require('node:path');
const {chromium}=require('playwright-core');
const source=path.resolve(process.argv[2]||'.');
const mount=process.argv[3]||'/';
assert.ok(['/','/ocf-website-staging/'].includes(mount),'explicit official or staging root');
const canonical=require(path.join(source,'assets/js/affirmations-data.js'));
const drafts=path.join(__dirname,'../docs/localization/affirmations-drafts');
const copy={
 es:{tag:'es',collection:'Colección',add:'Añadir mi propia afirmación',save:'Guardar afirmación',manage:'Administrar favoritos',
  status:'No se aplicarán cambios hasta que guardes.',query:'corazon',backup:'Copia de seguridad del sitio',
  export:'Exportar copia de seguridad del sitio',confirm:'Confirmar la importación y combinar los datos',
  invalid:'Copia de seguridad no compatible o dañada: el archivo JSON no es válido.',edit:'Editar: ',remove:'Eliminar: ',
  missing:'No se pudieron cargar las afirmaciones en español. Los datos guardados no se han modificado.',
  heading:'Mis afirmaciones',empty:'Tu lista de afirmaciones de la mañana está vacía.'},
 'pt-br':{tag:'pt-BR',collection:'Coleção',add:'Adicionar minha afirmação',save:'Salvar afirmação',manage:'Gerenciar favoritos',
  status:'Nada muda até você salvar.',query:'coracao',backup:'Backup do site',export:'Exportar backup do site',
  confirm:'Confirmar importação e mesclar',invalid:'Backup incompatível ou danificado: JSON inválido.',edit:'Editar: ',remove:'Remover: ',
  missing:'Não foi possível carregar as afirmações em português. Os dados salvos não foram modificados.',
  heading:'Minhas afirmações',empty:'Sua lista de afirmações da manhã está vazia.'},
};
const types={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.json':'application/json','.css':'text/css'};
const server=http.createServer((req,res)=>{
 const name=new URL(req.url,'http://127.0.0.1').pathname;
 if(!name.startsWith(mount))return res.writeHead(404).end();
 let file=path.resolve(source,name.slice(mount.length));
 if(file!==source&&!file.startsWith(source+path.sep))return res.writeHead(404).end();
 if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
 if(!fs.existsSync(file))return res.writeHead(404).end();
 res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});
 fs.createReadStream(file).pipe(res);
});
(async()=>{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const root='http://127.0.0.1:'+server.address().port+mount;
 let browser;
 try{
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||chromium.executablePath()});
  const context=async locale=>{
   const ctx=await browser.newContext({locale,viewport:{width:390,height:900},acceptDownloads:true,serviceWorkers:'block'});
   await ctx.route('**/*',r=>r.request().url().startsWith(root)?r.continue():r.abort());
   return ctx;
  };
  const state=page=>page.evaluate(()=>window.ocfPrivateLibrary.store.readAffirmations());
  const ready=page=>page.locator('[data-affirmation-controls]').waitFor();
  const card=(page,id)=>page.locator('.affirmation-card[data-affirmation-id="'+id+'"]');
  const backup=async (page,x)=>{
   await page.locator('[data-preferences-open]').click();
   await page.getByText(x.backup,{exact:true}).click();
   return page.locator('.preferences-backup');
  };
  for(const [locale,x] of Object.entries(copy)){
   const draft=JSON.parse(fs.readFileSync(path.join(drafts,x.tag+'.json'),'utf8'));
   const expected=Object.fromEntries(canonical.lines.map(row=>[row.id,draft.entries[row.id]]));
   assert.equal(Object.keys(expected).length,783);
   assert.equal(Object.keys(draft.entries).length,783);
   assert.ok(Object.values(expected).every(text=>typeof text==='string'&&text.trim()));
   const pair=Object.entries(Object.groupBy(canonical.lines.filter(row=>!row.archived),row=>expected[row.id]))
     .find(([,rows])=>rows.length>1);
   assert(pair,locale+' duplicate displayed words remain distinct IDs');
   const same=pair[1].map(row=>row.id),localText=pair[0];
   const ctx=await context(x.tag);
   try{
    const p=await ctx.newPage(),errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.goto(root+locale+'/my-morning/');
    await ready(p);
    assert.equal(await p.getByRole('heading',{name:x.heading,exact:true}).count(),1);
    assert.ok((await p.locator('[data-affirmation-list]').innerText()).startsWith(x.empty));
    await p.goto(root+locale+'/affirmations/');
    await ready(p);
    const collection=p.getByRole('combobox',{name:x.collection});
    await collection.selectOption('all');
    const allCards=p.locator('[data-affirmation-list] .affirmation-card');
    const more=p.locator('[data-affirmation-list] + button');
    for(let i=0;i<20&&await more.isVisible();i++)await more.click();
    assert.equal(await allCards.count(),783);
    const rows=await allCards.evaluateAll(items=>items.map(row=>[row.dataset.affirmationId,row.querySelector('.affirmation-text').textContent]));
    assert.equal(new Set(rows.map(([id])=>id)).size,783);
    assert.deepEqual(Object.fromEntries(rows),expected);
    const search=p.locator('[data-affirmation-search]');
    await collection.selectOption('public');
    await search.fill(x.query);
    const accentId='public:p-27fdfd03e09f80d855d6';
    await card(p,accentId).waitFor();
    assert.equal(await card(p,accentId).locator('.affirmation-text').innerText(),expected[accentId]);
    await search.fill(localText);
    for(const [i,id] of same.entries()){
     const heart=card(p,id).locator('.affirmation-heart');
     if(i===0){await heart.focus();await p.keyboard.press('Space');}else await heart.click();
     assert.equal(await heart.getAttribute('aria-pressed'),'true');
    }
    assert.deepEqual((await state(p)).favorites.slice().sort(),same.slice().sort());
    const text='Synthetic local affirmation Á / ç año';
    const edited=text+' revised';
    await p.getByRole('button',{name:x.add,exact:true}).click();
    const dialog=p.locator('.affirmation-dialog');
    assert.equal(await dialog.locator('[role=status]').innerText(),x.status);
    await dialog.locator('textarea').fill(text);
    await dialog.locator('input[type=checkbox]').check();
    await dialog.getByRole('button',{name:x.save,exact:true}).click();
    const custom=(await state(p)).custom.find(row=>row.text===text);
    assert(custom);
    assert.ok((await state(p)).favorites.includes(custom.id));
    if(locale==='es'){
     await search.fill('ano');
     assert.equal(await card(p,custom.id).count(),0,'Spanish ñ stays distinct from n');
     await search.fill('año');
     await card(p,custom.id).waitFor();
    }
    await p.goto(root+locale+'/my-morning/');
    await ready(p);
    assert.equal(await p.locator('.morning-affirmation').filter({hasText:localText}).count(),same.length);
    await p.getByRole('button',{name:x.manage,exact:true}).click();
    await card(p,custom.id).getByRole('button',{name:x.edit+text,exact:true}).click();
    await dialog.locator('textarea').fill(edited);
    await dialog.getByRole('button',{name:x.save,exact:true}).click();
    assert.equal((await state(p)).custom.find(row=>row.id===custom.id).text,edited);
    const section=await backup(p,x);
    const download=p.waitForEvent('download');
    await section.getByRole('button',{name:x.export,exact:true}).click();
    const bytes=fs.readFileSync(await (await download).path());
    const payload=JSON.parse(bytes).sections.library.affirmations;
    const savedIds=[...same,custom.id].sort();
    assert.deepEqual(payload.favorites.slice().sort(),savedIds);
    const clean=await context(x.tag);
    try{
     const guest=await clean.newPage();
     await guest.goto(root+locale+'/affirmations/');
     await ready(guest);
     const target=await backup(guest,x),input=target.locator('input[type=file]');
     await input.setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{')});
     await target.getByText(x.invalid,{exact:true}).waitFor();
     assert.deepEqual((await state(guest)).favorites,[]);
     await input.setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:bytes});
     await target.getByRole('button',{name:x.confirm,exact:true}).click();
     await guest.waitForFunction(ids=>window.ocfPrivateLibrary.store.readAffirmations().favorites.slice().sort().join('|')===ids.join('|'),savedIds);
     // Explicit English preference prevents auto-detection from changing the route.
     await guest.evaluate(()=>localStorage.setItem('ocf-site-language','en-US'));
     await guest.goto(root+'my-morning/');
     await ready(guest);
     for(const id of same){
      const original=canonical.lines.find(row=>row.id===id).text;
      assert.equal((await guest.locator('.morning-affirmation .affirmation-text').allTextContents()).filter(t=>t===original).length,1);
     }
     assert.ok((await state(guest)).custom.some(row=>row.id===custom.id&&row.text===edited));
     assert.deepEqual((await state(guest)).favorites.slice().sort(),savedIds);
    }finally{await clean.close();}
    // Missing localized display data must leave the saved browser data intact.
    const missing=await ctx.newPage();
    await missing.route('**/*-preview-affirmations.js*',r=>r.abort());
    await missing.goto(root+locale+'/affirmations/');
    await missing.getByText(x.missing,{exact:true}).waitFor();
    assert.equal(await missing.locator('[data-affirmation-controls]').isVisible(),false);
    await missing.waitForFunction(()=>!!window.ocfPrivateLibrary);
    assert.deepEqual((await state(missing)).favorites.slice().sort(),savedIds);
    await missing.close();
    const invalidPack=await ctx.newPage();
    await invalidPack.route('**/*-preview-affirmations.js*',r=>r.fulfill({contentType:'application/javascript',body:'window.'+(locale==='es'?'ocfStagedSpanishAffirmations':'ocfStagedPtBrAffirmations')+'={locale:"en-US",lines:[]};'}));
    await invalidPack.goto(root+locale+'/affirmations/');
    await invalidPack.getByText(x.missing,{exact:true}).waitFor();
    assert.equal(await invalidPack.locator('[data-affirmation-controls]').isVisible(),false);
    await invalidPack.waitForFunction(()=>!!window.ocfPrivateLibrary);
    assert.deepEqual((await state(invalidPack)).favorites.slice().sort(),savedIds);
    assert.deepEqual(errors,[]);
    console.log(locale+': 783 exact IDs/text, accents, duplicate favorites, custom edit, backup roundtrip and missing pack preservation verified.');
   }finally{await ctx.close();}
  }
 }finally{
  if(browser)await browser.close();
  server.closeAllConnections();
  await new Promise(resolve=>server.close(resolve));
 }
})().catch(error=>{console.error(error);process.exitCode=1;});
