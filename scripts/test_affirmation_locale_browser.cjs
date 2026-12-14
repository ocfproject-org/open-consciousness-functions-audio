// SPDX-License-Identifier: Apache-2.0
// Loopback-only smoke for the real affirmation page shells and browser store.
// Run after installing the website's normal Playwright test dependencies.
'use strict';
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {readFileSync}=require('node:fs');
const {createServer}=require('node:http');
const {resolve}=require('node:path');
const {chromium}=require('playwright');
const {build}=require('./affirmation_locale_projection.cjs');

const root=resolve(__dirname,'..');
const read=file=>readFileSync(resolve(root,file));
const localeDrafts='docs/localization/affirmations-drafts/';
const categories=JSON.parse(read(localeDrafts+'category-labels.json'));
const source=read('site/assets/js/affirmations-data.js');
const english=require('../site/assets/js/affirmations-state.js').data;
const id='public:p-27fdfd03e09f80d855d6';
const routes=new Map();
const js='application/javascript; charset=utf-8';

function shell(locale,morning,withPack=true) {
  const content=execFileSync(process.env.PYTHON||'python3',['-B','-c',
    'import sys; sys.path.insert(0, "scripts"); from affirmations_site import page; print(page(sys.argv[1] == "morning", preview_locale=None if sys.argv[2] == "en" else sys.argv[2]))',
    morning?'morning':'library',locale],{cwd:root,encoding:'utf8'});
  const scripts=['affirmations-data.js','affirmations-state.js','morning-state.js','learned.js'];
  if(locale!=='en'&&withPack) scripts.push(locale+'.js');
  return '<!doctype html><html lang="'+locale+'"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">'+
    '<meta name="viewport" content="width=device-width,initial-scale=1">'+
    scripts.map(name=>'<script src="/assets/js/'+name+'" defer></script>').join('')+
    '</head><body><dialog id="preferences"></dialog><div data-learned-panel data-learned-view="settings" data-learned-src="/subjects.json" hidden></div>'+
    content.replaceAll('../assets/','/assets/')+
    '</body></html>';
}
for(const name of ['affirmations-data.js','affirmations-state.js','morning-state.js','learned.js','affirmations.js']){
  routes.set('/assets/js/'+name,[js,read('site/assets/js/'+name)]);
}
routes.set('/assets/css/affirmations.css',['text/css',read('site/assets/css/affirmations.css')]);
routes.set('/subjects.json',['application/json','{"subjects":{}}']);
const projections={};
for(const locale of ['en','es','pt-BR']){
  if(locale!=='en'){
    projections[locale]=build(locale,read(localeDrafts+locale+'.json'),categories[locale],source);
    routes.set('/assets/js/'+locale+'.js',[js,'globalThis.ocfAffirmationsLocaleProjection = '+JSON.stringify(projections[locale]).replaceAll('<','\\u003c')+';']);
    routes.set('/'+locale+'/missing/',['text/html; charset=utf-8',shell(locale,false,false)]);
  }
  routes.set('/'+locale+'/affirmations/',['text/html; charset=utf-8',shell(locale,false)]);
  routes.set('/'+locale+'/my-morning/',['text/html; charset=utf-8',shell(locale,true)]);
}

async function main(){
  const server=createServer((req,res)=>{
    const asset=routes.get(req.url);
    if(!asset||req.method!=='GET'){res.writeHead(404).end();return;}
    res.writeHead(200,{'Content-Type':asset[0],'X-Robots-Tag':'noindex, nofollow, noarchive'}).end(asset[1]);
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const origin='http://127.0.0.1:'+server.address().port;
  let browser;
  try {
    browser=await chromium.launch(process.env.OCF_PREVIEW_CHROMIUM?{executablePath:process.env.OCF_PREVIEW_CHROMIUM}:{});
    for(const locale of ['es','pt-BR']){
      const context=await browser.newContext({viewport:{width:375,height:812},serviceWorkers:'block'});
      const errors=[],outside=[];
      await context.route('**/*',route=>{
        const req=route.request();
        if(new URL(req.url()).origin===origin && req.method()==='GET') return route.continue();
        outside.push(req.url());return route.abort();
      });
      const page=await context.newPage();
      page.on('pageerror',error=>errors.push(String(error)));
      await page.goto(origin+'/'+locale+'/affirmations/');
      await page.locator('[data-affirmation-controls]').waitFor();
      assert.equal(await page.getByRole('heading',{level:1}).textContent(),locale==='es'?'Afirmaciones':'Afirmações');
      await page.getByRole('searchbox',{name:locale==='es'?'Buscar afirmaciones':'Buscar afirmações'}).fill(locale==='es'?'corazon':'coracao');
      const item=page.locator('.affirmation-card[data-affirmation-id="'+id+'"]');
      assert.equal(await item.locator('.affirmation-text').textContent(),projections[locale].entries[id]);
      const favorite=item.locator('.affirmation-heart');
      assert.equal(await favorite.getAttribute('title'),locale==='es'?'Guardar en Mi mañana':'Salvar em Minha manhã');
      const add=page.getByRole('button',{name:locale==='es'?'Añadir mi propia afirmación':'Adicionar minha própria afirmação',exact:true});
      await add.click();
      const editor=page.locator('.affirmation-dialog');
      assert.equal(await editor.locator('h2').textContent(),await add.textContent());
      await editor.getByRole('button',{name:'Cancelar',exact:true}).click();
      assert.equal(await editor.isVisible(),false);
      assert.equal(await page.getByRole('combobox',{name:locale==='es'?'Colección':'Coleção',exact:true}).count(),1);
      await favorite.focus();await page.keyboard.press('Space');
      assert.equal(await favorite.getAttribute('aria-pressed'),'true');
      assert.deepEqual(await page.evaluate(()=>window.ocfPrivateLibrary.store.readAffirmations().favorites),[id]);
      await page.locator('.affirmation-nav a').last().click();
      const morning=page.locator('.morning-affirmation .affirmation-text');
      await morning.waitFor();
      assert.equal(await page.getByRole('heading',{level:1}).textContent(),locale==='es'?'Mi mañana':'Minha manhã');
      assert.equal(await page.getByRole('button',{name:locale==='es'?'Gestionar favoritos':'Gerenciar favoritos',exact:true}).count(),1);
      assert.equal(await morning.textContent(),projections[locale].entries[id]);
      await page.getByRole('button',{name:locale==='es'?'Gestionar favoritos':'Gerenciar favoritos',exact:true}).click();
      await page.getByRole('button',{name:locale==='es'?'Añadir mi propia afirmación':'Adicionar minha própria afirmação',exact:true}).click();
      const custom='Synthetic personal text Á / ç';
      const edited=custom+' ✓';
      await editor.locator('textarea').fill(custom);
      await editor.getByRole('button',{name:locale==='es'?'Guardar afirmación':'Salvar afirmação',exact:true}).click();
      assert.equal(await page.locator('.affirmation-text').getByText(custom,{exact:true}).count(),1);
      await page.reload();
      await page.locator('[data-affirmation-controls]').waitFor();
      assert.match(await page.locator('[data-affirmation-count]').textContent(),locale==='es'?/2 afirmaciones guardadas/:/2 afirmações salvas/);
      await page.getByRole('button',{name:locale==='es'?'Gestionar favoritos':'Gerenciar favoritos',exact:true}).click();
      await page.getByRole('button',{name:'Editar: '+custom,exact:true}).click();
      await editor.locator('textarea').fill(edited);
      await editor.getByRole('button',{name:locale==='es'?'Guardar afirmación':'Salvar afirmação',exact:true}).click();
      const remove=page.getByRole('button',{name:(locale==='es'?'Eliminar: ':'Remover: ')+edited,exact:true});
      for(const accepted of [false,true]){
        const confirmation=new Promise((resolve,reject)=>page.once('dialog',async dialog=>{
          try {
            assert.match(dialog.message(),locale==='es'?/^¿Eliminar esta afirmación/:/^Remover esta afirmação/);
            await (accepted?dialog.accept():dialog.dismiss());resolve();
          } catch(error){await dialog.dismiss();reject(error);}
        }));
        await Promise.all([remove.click(),confirmation]);
        assert.equal(await page.locator('.affirmation-text').getByText(edited,{exact:true}).count(),accepted?0:1);
      }
      assert.deepEqual(await page.evaluate(()=>window.ocfPrivateLibrary.store.readAffirmations()),{custom:[],favorites:[id]});
      await page.close();
      const reopened=await context.newPage();
      reopened.on('pageerror',error=>errors.push(String(error)));
      await reopened.goto(origin+'/'+locale+'/my-morning/');
      await reopened.locator('.morning-affirmation').waitFor();
      assert.equal(await reopened.locator('.morning-affirmation .affirmation-text').textContent(),projections[locale].entries[id]);
      await reopened.goto(origin+'/en/my-morning/');
      await reopened.locator('.morning-affirmation').waitFor();
      assert.equal(await reopened.locator('.morning-affirmation .affirmation-text').textContent(),english.lines.find(row=>row.id===id).text);
      await reopened.goto(origin+'/'+locale+'/missing/');
      assert.match(await reopened.locator('[data-affirmation-status]').textContent(),locale==='es'?/No se pudieron cargar/:/Não foi possível carregar/);
      assert.equal(await reopened.locator('[data-affirmation-controls]').isVisible(),false);
      assert.deepEqual(await reopened.evaluate(()=>window.ocfPrivateLibrary?.store.readAffirmations().favorites),[id]);
      assert.deepEqual(errors,[]);assert.deepEqual(outside,[]);
      await context.close();
      console.log(locale+': unaccented search, keyboard favorite, reopen My Morning, unchanged English text and fail-closed missing pack passed.');
    }
  } finally {
    await browser?.close();
    await new Promise(resolve=>server.close(resolve));
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
