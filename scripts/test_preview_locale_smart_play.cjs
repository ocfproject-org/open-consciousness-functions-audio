const fs=require('node:fs'), p=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
(async()=>{
 const root=p.resolve(process.argv[2]),prefix='/';
 const app=http.createServer((req,res)=>{
   const path=new URL(req.url,'http://localhost').pathname;
   if(!path.startsWith(prefix))return res.writeHead(404).end();
   let file=p.resolve(root,path.slice(prefix.length));
   if(file!==root&&!file.startsWith(root+'/')) return res.writeHead(404).end();
   if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=p.join(file,'index.html');
   if(!fs.existsSync(file))return res.writeHead(404).end();
   const types={'.html':'text/html; charset=utf-8','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.json':'application/json'};
   res.writeHead(200,{'Content-Type':types[p.extname(file)]||'application/octet-stream'});fs.createReadStream(file).pipe(res);
 });
 await new Promise(r=>app.listen(0,'127.0.0.1',r)); let browser;
 try{
   browser=await chromium.launch({headless:true,args:['--no-sandbox']});
   for(const [lang,width,route] of [['es',390,'es/'],['en-US',1280,'']]){
     const page=await browser.newPage({locale:lang,viewport:{width,height:920}});
     const errors=[];page.on('pageerror',e=>errors.push(e.message));
     const origin='http://127.0.0.1:'+app.address().port;
     await page.goto(origin+prefix+route+'functions/OCF-BOD-003/#listening',{waitUntil:'domcontentloaded'});
     const options=await page.evaluate(async()=>{
       const endpoint=await window.ocfPublicSmartAudio;
       if(!endpoint)return null;
       const reply=await fetch(endpoint+'options/OCF-BOD-003');
       return {endpoint,code:reply.status, options:await reply.json()};
     });
     assert.equal(options?.endpoint,prefix+'__ocf-smart/',JSON.stringify(errors));
     assert.equal(options?.code,200);
     assert.ok(options.options.controls.length>=2);
     const visible=page.locator('.ocf-local-smart-gear:visible').first();
     await visible.click({timeout:12000});
     const name=lang==='es'?'Ajustes de Smart Play':'Smart Play settings';
     assert.equal(await visible.getAttribute('aria-label'),name);
     const dialog=page.getByRole('dialog',{name:'Smart Play'});
     assert.equal(await dialog.locator('select').first().locator('option[value="full"]').textContent(),lang==='es'?'Guía completa':'Full guidance');
     await dialog.locator('select').first().selectOption('full');
     await dialog.getByRole('button',{name:lang==='es'?'Aplicar':'Apply',exact:true}).click();
     await page.waitForFunction(()=>[...document.querySelectorAll('audio')].some(a=>a.dataset.localSmartActive==='true'),{},{timeout:10000});
     const playback=await page.evaluate(async()=>{
       const track=[...document.querySelectorAll('audio')].find(a=>a.dataset.localSmartActive==='true');
       const r=await fetch(track.src,{headers:{Range:'bytes=0-4095'}});
       const bytes=new Uint8Array(await r.arrayBuffer());
       return {url:track.src,code:r.status,bytes:bytes.length,header:String.fromCharCode(...bytes.slice(0,4)),paused:track.paused};
     });
     assert.ok(playback.url.startsWith(origin+prefix+'__ocf-smart/audio/OCF-BOD-003.flac?'));
     assert.equal(playback.code,206,JSON.stringify(playback));
     assert.equal(playback.bytes,4096);
     assert.equal(playback.header,'fLaC');
     assert.equal(playback.paused,true);
     console.log(lang,width,'scoped worker, guidance change, exact FLAC range and paused state verified');
     await page.close();
   }
 }finally{if(browser)await browser.close();app.closeAllConnections();await new Promise(r=>app.close(r));}
})().catch(e=>{console.error(e);process.exit(1);});
