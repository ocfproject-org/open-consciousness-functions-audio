// SPDX-License-Identifier: Apache-2.0
// Verify actual shared Preferences across all localized routes; no deployment.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const http=require('node:http');
const path=require('node:path');
const {chromium}=require('playwright-core');
const source=path.resolve(process.argv[2]||'.');
const mount=process.argv[3]||'/';
assert.ok(['/','/ocf-website-staging/'].includes(mount));
const locales={
 es:{lang:'es',summary:'Copia de seguridad del sitio',export:'Exportar copia de seguridad del sitio',confirm:'Confirmar la importación y combinar los datos',cancel:'Cancelar importación',
  scopes:['Preferencias del sitio y del audio','Ajustes de Smart Play','Elementos guardados'],
  invalid:'Copia de seguridad no compatible o dañada: el archivo JSON no es válido.',
  invalidSettings:/La copia de ajustes no es compatible o no es válida/,invalidSmart:/La copia de ajustes de Smart Play no es compatible o no es válida/,
  invalidSite:/La copia del sitio no es compatible/,oversize:/supera el límite de importación/,
  rolledBack:/No se cambiaron/,rollbackFailed:/no se pudieron recuperar algunos ajustes/,
  included:'Incluido:',unchanged:'Los demás datos se conservan sin cambios.',preview:'Vista previa: tema negro; edición de audio más reciente; formato FLAC.',
  smartPreview:'Restaura los ajustes predeterminados de Smart Play y combina los ajustes de 1 sesión guardada. Estas opciones no reinician la reproducción actual.',
  validated:'Copia validada. No cambiará nada hasta que confirmes.',cancelled:'Importación cancelada. No se cambió nada.',
  complete:['Se restauraron los ajustes predeterminados de Smart Play y las sesiones incluidas.','Se aplicaron los ajustes del sitio.'],
  libraryPreview:'afirmaciones personalizadas y',libraryResult:'afirmaciones personalizadas',theme:'Tema:',latest:'Más reciente',learned:'Elementos guardados'},
 'pt-br':{lang:'pt-BR',summary:'Backup do site',export:'Exportar backup do site',confirm:'Confirmar importação e mesclar',cancel:'Cancelar importação',
  scopes:['Preferências do site e do áudio','Configurações do Smart Play','Itens salvos'],
  invalid:'Backup incompatível ou danificado: JSON inválido.',
  invalidSettings:/Backup de configurações incompatível ou inválido/,invalidSmart:/Backup das configurações do Smart Play incompatível ou inválido/,
  invalidSite:/Backup do site incompatível/,oversize:/supera o limite de importação/,
  rolledBack:/não foram alteradas/,rollbackFailed:/não puderam ser restauradas/,
  included:'Incluído:',unchanged:'Os outros dados permanecem inalterados.',preview:'Prévia: tema preto; edição de áudio mais recente; formato FLAC.',
  smartPreview:'Restaura as configurações padrão do Smart Play e combina as configurações de 1 sessão salva. Essas opções não reiniciam a reprodução atual.',
  validated:'Backup validado. Nada muda até você confirmar.',cancelled:'Importação cancelada. Nada mudou.',
  complete:['As configurações padrão do Smart Play e as sessões incluídas foram restauradas.','As preferências do site foram aplicadas.'],
  libraryPreview:'afirmações personalizadas e',libraryResult:'frases personalizadas',theme:'Tema:',latest:'Mais recente',learned:'Itens salvos'},
};
const walk=folder=>fs.readdirSync(folder,{withFileTypes:true}).flatMap(entry=>{
 const name=path.join(folder,entry.name);
 return entry.isDirectory()?walk(name):entry.isFile()&&entry.name==='index.html'?[name]:[];
});
function verifyRoutes(){
 for(const [locale,x] of Object.entries(locales)){
  const pages=walk(path.join(source,locale));
  assert.equal(pages.length,90,locale+' exact pinned route inventory');
  let count=0;
  for(const page of pages){
   const text=fs.readFileSync(page,'utf8');
   const scripts=[...text.matchAll(/<script[^>]+src="([^"]+)"/g)].map(m=>m[1]);
   const backups=scripts.filter(value=>/preferences-backup(?:-es|-pt-br)?\.js(?:\?|$)/.test(value));
   if(locale==='es'&&page.endsWith(path.join('es','listening','stereo-check','index.html'))){assert.deepEqual(backups,[]);continue;}
   assert.deepEqual(backups,[mount+locale+'/practice-assets/js/preferences-backup-'+locale+'.js?v=locale-backup-2'],page);
   count++;
   const learned=scripts.filter(value=>/\/learned(?:-es|-ui)?\.js(?:\?|$)/.test(value));
   assert.deepEqual(learned,[mount+(locale==='es'?'es/practice-assets/js/learned-es.js':'pt-br/assets/learned-ui.js')+'?v=locale-backup-2'],page);
   const editions=scripts.filter(value=>/(?:\/editions(?:-es|-pt-br)?|\/download-editions)\.js(?:\?|$)/.test(value));
   if(editions.length)assert.deepEqual(editions,[mount+(locale==='es'?'es/assets/ui/editions.js':'pt-br/assets/download-editions.js')+'?v=locale-backup-2'],page);
   for(const script of [...backups,...learned,...editions]){
    assert.ok(fs.existsSync(path.join(source,script.slice(mount.length).split('?')[0])),script);
   }
  }
  assert.equal(count,locale==='es'?89:90);
 }
}
verifyRoutes();
const en=require(path.join(source,'assets/js/preferences-backup.js'));
const models=Object.fromEntries(Object.keys(locales).map(locale=>[locale,require(path.join(source,locale,'practice-assets/js/preferences-backup-'+locale+'.js'))]));
const settings={kind:'ocf-site-preferences',schema:1,theme:'black',edition:'latest',format:'flac'};
const smart={kind:'ocf-smart-play-preferences',schema:1,default:{mode:'full',choices:{relaxation:'short'}},sessions:{'synthetic-session':{mode:'standard',choices:{}}}};
const multi={kind:'ocf-site-backup',schema:1,sections:{settings,smartPlay:smart}};
const key='ocf.smart-play.preferences.v1';
const unrelated=key+'.session.other';
const selected=key+'.session.synthetic-session';
class Storage {
 constructor(values,fail=[]){Object.assign(this,values);Object.defineProperty(this,'fail',{value:fail,writable:true});}
 getItem(k){return Object.hasOwn(this,k)?this[k]:null;}
 setItem(k,v){const n=this.fail.indexOf(k);if(n>=0){this.fail.splice(n,1);throw Error('synthetic storage failure');}this[k]=v;}
 removeItem(k){delete this[k];}
}
for(const [locale,x] of Object.entries(locales)){
 const model=models[locale],editions=['0.3.0'];
 for(const payload of [settings,smart,multi,{kind:'ocf-smart-play-preferences',schema:1,default:{preset:'full'},sessions:{}}]){
  const text=JSON.stringify(payload);
  assert.deepEqual(model.decode(text,editions),en.decode(text,editions));
 }
 for(const [bad,pattern] of [
  ['{',error=>error.message===x.invalid],
  [JSON.stringify({...settings,theme:'unsafe'}),x.invalidSettings],
  [JSON.stringify({...smart,default:{mode:'invalid',choices:{}}}),x.invalidSmart],
  [JSON.stringify({kind:'ocf-site-backup',schema:1,sections:{}}),x.invalidSite],
  ['x'.repeat(model.TOTAL_LIMIT+1),x.oversize],
 ])assert.throws(()=>model.decode(bad,editions),pattern,locale);
 const before={[key]:JSON.stringify({mode:'standard',choices:{}}),[unrelated]:JSON.stringify({mode:'advanced',choices:{}})};
 const storage=new Storage(before);
 model.applySmart(storage,smart);
 assert.deepEqual(JSON.parse(storage.getItem(key)),smart.default);
 assert.deepEqual(JSON.parse(storage.getItem(selected)),smart.sessions['synthetic-session']);
 assert.equal(storage.getItem(unrelated),before[unrelated]);
 const rolledBack=new Storage(before,[selected]);
 assert.throws(()=>model.applySmart(rolledBack,smart),x.rolledBack);
 assert.equal(rolledBack.getItem(key),before[key]);
 assert.equal(rolledBack.getItem(selected),null);
 const rollbackFailed=new Storage(before);
 let writes=0;
 rollbackFailed.setItem=function(k,v){if(++writes>=2)throw Error('synthetic rollback failure');this[k]=v;};
 assert.throws(()=>model.applySmart(rollbackFailed,smart),x.rollbackFailed);
}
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
  for(const [locale,x] of Object.entries(locales)){
   const ctx=await browser.newContext({locale:x.lang,viewport:{width:390,height:900},acceptDownloads:true,serviceWorkers:'block'});
   await ctx.route('**/*',r=>r.request().url().startsWith(root)?r.continue():r.abort());
   const p=await ctx.newPage(),errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   try{
    const open=async()=>{
     await p.locator('[data-preferences-open]').click();
     await p.getByText(x.summary,{exact:true}).click();
     return p.locator('.preferences-backup');
    };
    for(const route of ['', 'functions/OCF-FND-001/', 'affirmations/','my-morning/']){
     await p.goto(root+locale+'/'+route);
     await p.waitForFunction(()=>!!window.ocfPrivateLibrary&&!!window.ocfEditions);
     const section=await open();
     const content=await section.innerText();
     for(const label of x.scopes)assert.ok(content.includes(label),locale+route+label);
     assert.equal(await p.locator('#preferences').getByRole('heading',{name:x.learned,exact:true}).count(),1);
     assert.match(await p.locator('[data-theme-toggle]').innerText(),new RegExp('^'+x.theme));
     assert.match(await p.locator('#edition-filter option[value=latest]').innerText(),new RegExp('^'+x.latest));
     await p.keyboard.press('Escape');
    }
    await p.goto(root+locale+'/affirmations/');
    await p.waitForFunction(()=>!!window.ocfPrivateLibrary&&!!window.ocfEditions);
    await p.evaluate(({unrelated})=>localStorage.setItem(unrelated,JSON.stringify({mode:'advanced',choices:{}})),{unrelated});
    const section=await open(),input=section.locator('input[type=file]');
    const fixture=await p.evaluate(async()=>await window.ocfPrivateLibrary.backup.snapshot());
    const id='public:p-27fdfd03e09f80d855d6';
    fixture.affirmations.favorites=[id];
    const payload={...multi,sections:{...multi.sections,library:fixture}};
    const set=body=>input.setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:Buffer.from(body)});
    const state=()=>p.evaluate(({key,selected,unrelated})=>({theme:document.querySelector('[data-theme-toggle]').dataset.themePreference,
      edition:document.getElementById('edition-filter').value,format:document.getElementById('format-filter').value,
      smart:localStorage.getItem(key),session:localStorage.getItem(selected),unrelated:localStorage.getItem(unrelated),
      favorites:window.ocfPrivateLibrary.store.readAffirmations().favorites}),{key,selected,unrelated});
    const before=await state();
    await set('{');
    await section.getByText(x.invalid,{exact:true}).waitFor();
    assert.deepEqual(await state(),before);
    await set(JSON.stringify(payload));
    await section.getByText(x.validated,{exact:true}).waitFor();
    const preview=await section.innerText();
    for(const expected of [x.included,x.unchanged,x.preview,x.smartPreview,x.libraryPreview])assert.ok(preview.includes(expected),locale+': '+expected);
    assert.deepEqual(await state(),before);
    await section.getByRole('button',{name:x.cancel,exact:true}).click();
    await section.getByText(x.cancelled,{exact:true}).waitFor();
    assert.deepEqual(await state(),before);
    await set(JSON.stringify(payload));
    await section.getByRole('button',{name:x.confirm,exact:true}).click();
    await p.waitForFunction(({key,id})=>localStorage.getItem(key)&&window.ocfPrivateLibrary.store.readAffirmations().favorites.includes(id),{key,id});
    const result=await state();
    assert.equal(result.theme,'black');assert.equal(result.edition,'latest');assert.equal(result.format,'flac');
    assert.deepEqual(JSON.parse(result.smart),smart.default);assert.deepEqual(JSON.parse(result.session),smart.sessions['synthetic-session']);
    assert.equal(result.unrelated,before.unrelated);assert.deepEqual(result.favorites,[id]);
    await section.getByRole('button',{name:x.confirm,exact:true}).waitFor({state:'detached'});
    const complete=await section.innerText();
    for(const phrase of [x.libraryResult,...x.complete])assert.ok(complete.includes(phrase),locale+': '+phrase);
    const dl=p.waitForEvent('download');
    await section.getByRole('button',{name:x.export,exact:true}).click();
    const saved=JSON.parse(fs.readFileSync(await (await dl).path()));
    assert.deepEqual(models[locale].validate(JSON.stringify(saved.sections.settings),['0.3.0']),settings);
    assert.deepEqual(saved.sections.library.affirmations.favorites,[id]);
    assert.deepEqual(saved.sections.smartPlay.default,smart.default);
    assert.deepEqual(saved.sections.smartPlay.sessions['synthetic-session'],smart.sessions['synthetic-session']);
    assert.deepEqual(errors,[]);
    console.log(locale+': actual Preferences routes; invalid/cancel/preview/restore/export; stable keys and unrelated session preserved.');
   }finally{await ctx.close();}
  }
 }finally{
  if(browser)await browser.close();
  server.closeAllConnections();
  await new Promise(resolve=>server.close(resolve));
 }
})().catch(error=>{console.error(error);process.exitCode=1;});
