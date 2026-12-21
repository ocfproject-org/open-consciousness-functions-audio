const fs=require('node:fs'),p=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
(async()=>{
 const root=p.resolve(process.argv[2]);
 const s=http.createServer((req,res)=>{
  let file=p.resolve(root,'.'+new URL(req.url,'http://127.0.0.1').pathname);
  if(file!==root&&!file.startsWith(root+'/'))return res.writeHead(404).end();
  if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=p.join(file,'index.html');
  if(!fs.existsSync(file))return res.writeHead(404).end();
  const types={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.txt':'text/plain; charset=utf-8'};
  res.writeHead(200,{'Content-Type':types[p.extname(file)]||'application/octet-stream'});
  fs.createReadStream(file).pipe(res);
 });
 await new Promise(r=>s.listen(0,'127.0.0.1',r)); let b;
 const url='http://127.0.0.1:'+s.address().port;
 try {
  b=await chromium.launch({headless:true,args:['--no-sandbox']});
  for(const width of [390,1280]){
   const c=await b.newContext({viewport:{width,height:900},locale:'es-MX'});
   const pg=await c.newPage();
   await pg.goto(url+'/functions/OCF-BOD-003/#listening');
   await pg.waitForURL('**/es/functions/OCF-BOD-003/#listening',{timeout:10000});
   assert.equal(await pg.locator('h1').textContent(),'Alivio');
   const usage=pg.locator('details.discovery-details').filter({hasText:'Ejemplos de uso habitual'});
   await usage.locator('summary').click({timeout:8000});
   assert.match(await usage.innerText(),/Si una molestia leve y familiar/);
   assert.doesNotMatch(await usage.innerText(),/When minor familiar discomfort/);
   const pick=pg.locator('[data-ocf-language-picker]');
   await pg.locator('#ocf-staging-language summary').click();
   await pick.locator('select').selectOption('en-US');
   await pick.locator('button').click();
   await pg.waitForURL('**/functions/OCF-BOD-003/#listening',{timeout:10000});
   assert.equal(await pg.locator('h1').textContent(),'Comfort');
   await pg.reload();
   assert.equal(await pg.locator('h1').textContent(),'Comfort');
   await pg.goto(url+'/es/learn/glossary/');
   assert.match(await pg.locator('html').getAttribute('lang'),/^es/);
   assert.ok(await pg.locator('body').evaluate(x=>x.scrollWidth<=innerWidth+1));
   await pg.goto(url+'/es/learn/faq/');
   assert.match(await pg.locator('h1').textContent(),/Preguntas/i);
   const query=pg.locator('[data-learn-query]');
   await query.fill('estéreo');
   assert.ok(await pg.locator('[data-learn-entry]:visible').count()>0);
   const response=await c.request.get(url+'/es/transcriptions/OCF-BOD-003-es.txt');
   assert.equal(response.status(),200); assert.ok((await response.text()).length>200);
   await c.close();
  }
  // Use the production header at the owner's phone size, the narrowest
  // supported layout and both sides of the mobile-navigation breakpoint.
  for(const [width, colorScheme] of [[320,'dark'],[390,'dark'],[768,'light'],[1080,'light'],[1081,'light'],[1280,'light']]){
   for(const [locale, route] of [['en-US','/'],['es-MX','/es/']]){
    const c=await b.newContext({viewport:{width,height:900},locale,colorScheme});
    try {
     const pg=await c.newPage();
     await pg.goto(url+route);
     const header=pg.locator('.site-header');
     const switcher=header.locator('#ocf-staging-language');
     const toggle=switcher.locator('summary');
     const form=switcher.locator('form');
     const select=form.locator('select');
     const apply=form.locator('button');
     const prefs=header.locator('[data-preferences-open]');
     await toggle.waitFor();
     const label=width+'px '+locale;
     assert.equal(await form.isVisible(),false,label+' no extra language row');
     const [button,settings,brand]=await Promise.all([
      toggle.boundingBox(),prefs.boundingBox(),header.locator('.brand-mark').boundingBox()
     ]);
     assert.ok(button.width>=44 && button.height>=44,label+' language touch target');
     assert.ok(brand.x+brand.width<=settings.x && settings.x+settings.width<=button.x,label+' separate controls');
     assert.ok(Math.abs(button.y+button.height/2-settings.y-settings.height/2)<=1,label+' same header row');
     await toggle.focus();
     await pg.keyboard.press('Enter');
     const [field,applyBox,panel]=await Promise.all([
      select.boundingBox(),apply.boundingBox(),switcher.locator('.ocf-language-panel').boundingBox()
     ]);
     assert.ok(panel && panel.x>=0 && panel.x+panel.width<=width,label+' panel stays in viewport');
     assert.ok(field && applyBox && field.x+field.width<=applyBox.x && field.height>=44 && applyBox.height>=44,label+' unclipped picker');
     await toggle.click();
     assert.equal(await form.isVisible(),false);
     if(width<=1080){
      const menu=header.locator('.mobile-nav');
      const menuButton=menu.locator('summary');
      const menuToggle=await menuButton.boundingBox();
      assert.ok(menuToggle && Math.abs(menuToggle.y+menuToggle.height/2-button.y-button.height/2)<=1,label+' Menu stays in header row');
      await menuButton.click();
      assert.ok(await menu.locator('nav a').first().isVisible(),label+' existing mobile menu still opens');
      await menuButton.click();
     }
     assert.ok(await header.evaluate(x=>x.scrollWidth<=x.clientWidth+1),label+' no overflow');
    } finally {await c.close();}
   }
  }
  const noScript=await b.newContext({javaScriptEnabled:false,viewport:{width:390,height:900}});
  try {
   const pg=await noScript.newPage();
   await pg.goto(url+'/');
   await pg.locator('.site-header #ocf-staging-language summary').click();
   await pg.locator('.site-header #ocf-staging-language noscript a[lang=es]').click();
   await pg.waitForURL('**/es/');
   await pg.locator('.site-header #ocf-staging-language summary').click();
   await pg.locator('.site-header #ocf-staging-language noscript a[lang=en-US]').click();
   await pg.waitForURL(url+'/');
  } finally {await noScript.close();}
  console.log('Language switcher alignment passed in both locales at six widths, including expanded menu and no-JS navigation.');
  console.log('Official-path rehearsal in Chrome phone and desktop: auto-locale, saved override, English restoration, Glossary and transcript passed.');
 } finally {if(b)await b.close();s.closeAllConnections();await new Promise(r=>s.close(r));}
})().catch(e=>{console.error(e);process.exit(1);});
