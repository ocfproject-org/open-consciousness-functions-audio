'use strict';
const fs=require('fs'),http=require('http'),path=require('path'),assert=require('assert/strict');
const {chromium}=require('playwright-core');
const stage=path.resolve(process.argv[2]);
const manifest=JSON.parse(fs.readFileSync(path.join(path.dirname(stage),'routing-receipt.json')));
const routes=Object.keys(manifest.routes);
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.json':'application/json','.txt':'text/plain; charset=utf-8'};
const server=http.createServer((req,res)=>{
  const url=new URL(req.url,'http://127.0.0.1');
  let f=path.resolve(stage,decodeURIComponent(url.pathname.slice(1)));
  if(f!==stage&&!f.startsWith(stage+path.sep))return res.writeHead(404).end();
  if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');
  if(!fs.existsSync(f)||!fs.statSync(f).isFile())return res.writeHead(404).end();
  if(/\.(mp3|flac|wav|ogg|m4a|mp4|webm)$/i.test(f))return res.writeHead(403).end();
  res.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream','Cache-Control':'no-store'});
  fs.createReadStream(f).pipe(res);
});
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const home='http://127.0.0.1:'+server.address().port+'/';
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM,args:['--mute-audio','--disable-background-networking','--no-sandbox','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
 const result={scope:'private offline 89-route visual/runtime coverage, no deployment',routes:[],overflows:[],errors:[]};
 try{
  for(const width of [320,1280]){
   const ctx=await browser.newContext({locale:'zh-CN',viewport:{width,height:900},serviceWorkers:'block'});
   await ctx.route('**/*',r=>r.request().url().startsWith(home)&&r.request().resourceType()!=='media'&&!/\.(?:mp3|flac|wav|ogg|m4a|mp4|webm)(?:\?|$)/i.test(r.request().url())?r.continue():r.abort());
   await ctx.addInitScript(()=>{localStorage.setItem('ocf-site-language','zh-Hans');localStorage.setItem('ocf-theme','black')});
   const p=await ctx.newPage();let err=[];p.on('pageerror',e=>err.push(e.message));
   for(const route of routes){
    err=[];const target=home+'zh-hans/'+route;
    const response=await p.goto(target,{waitUntil:'domcontentloaded'});assert.equal(response.status(),200);
    await p.waitForFunction(()=>document.documentElement.lang==='zh-Hans'&&document.documentElement.dataset.theme==='black');
    const detail=await p.evaluate(()=>{
     const h=document.querySelector('main h1'),main=document.querySelector('main');
     const nav=document.querySelector('#ocf-staging-language');
     return {heading:h?.textContent?.trim()||'',width:document.documentElement.scrollWidth,viewport:innerWidth,navigation:nav?.querySelectorAll('select option').length,main:!!main};
    });
    // Deprecated practice-chains route is a redirect shell with no main h1.
    if(route!=='practice-chains/')assert(detail.heading&&detail.main,JSON.stringify({route,detail}));
    assert.equal(detail.navigation,6,route);
    if(detail.width>width+1)result.overflows.push({width,route,documentWidth:detail.width});
    if(err.length)result.errors.push({width,route,err});
    result.routes.push({width,route,heading:detail.heading,url:p.url()});
   }
   await ctx.close();console.log(width+'px: '+routes.length+' localized route documents and navigation controls checked');
  }
 }finally{await browser.close();server.close();}
 fs.writeFileSync(path.join(path.dirname(stage),'full-route-browser-receipt.json'),JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify({routeChecks:result.routes.length,overflows:result.overflows,errors:result.errors}));
 assert.deepEqual(result.errors,[]);
 assert.deepEqual(result.overflows,[]);
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
