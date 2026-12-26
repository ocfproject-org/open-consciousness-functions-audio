// Local-only browser acceptance for exact adopted Apple support/privacy routes.
// No downloads, remote requests, media playback, or submissions.
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const {chromium}=require('playwright-core');
const stage=path.resolve(process.argv[2]);
const plan=require('../docs/localization/apple-store-pages-admission.json');
const copy=require('../docs/localization/apple-store-pages-review.json').locales;
const locales={en:'',es:'es/','pt-BR':'pt-br/',fr:'fr/'};
const server=http.createServer((req,res)=>{
  let file=path.resolve(stage,'.'+new URL(req.url,'http://127.0.0.1').pathname);
  if((file!==stage&&!file.startsWith(stage+path.sep))||/\.(mp3|flac|wav|ogg|m4a|mp4|webm)$/i.test(file))return res.writeHead(403).end();
  if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
  if(!fs.existsSync(file)||!fs.statSync(file).isFile())return res.writeHead(404).end();
  const type={'.html':'text/html; charset=utf-8','.js':'application/javascript','.css':'text/css','.json':'application/json','.png':'image/png'}[path.extname(file)]||'application/octet-stream';
  res.writeHead(200,{'Content-Type':type,'Cache-Control':'no-store'});fs.createReadStream(file).pipe(res);
});
(async()=>{
  assert.equal(plan.enabled,true,'Apple browser gate requires actual enabled candidate');
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const home='http://127.0.0.1:'+server.address().port+'/';
  let browser;
  try{
    browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||chromium.executablePath(),args:['--mute-audio','--disable-background-networking','--no-sandbox','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
    for(const width of [320,375,1280]){
      for(const [locale,prefix] of Object.entries(locales)){
        const ctx=await browser.newContext({viewport:{width,height:900},locale:locale==='en'?'en-US':locale,serviceWorkers:'block'});
        await ctx.route('**/*',r=>r.request().url().startsWith(home)&&r.request().resourceType()!=='media'?r.continue():r.abort());
        const p=await ctx.newPage(), errors=[];p.on('pageerror',e=>errors.push(e.message));
        await p.goto(home+prefix+'native-apps/');
        const nav=p.locator('#apple-app-support-privacy');await nav.waitFor();
        await nav.getByRole('link',{name:copy[locale].supportTitle,exact:true}).click();
        await p.waitForURL(home+prefix+'apple-support/index.html');
        assert.equal(await p.locator('html').getAttribute('lang'),locale);
        assert.equal(await p.locator('header nav a[aria-current=page]').getAttribute('hreflang'),locale);
        const verifyText=async()=>{
          const body=await p.locator('main').innerText();
          assert(body.includes(plan.adoption.effective_date));
          assert(body.includes(plan.adoption.scope==='prospective-apple-source'?plan.adoption.app_revision:plan.adoption.covered_version));
          assert(body.includes('Michael Ramsey'));
          assert(body.includes('ocf-app@ocfproject.org'));
        };
        await verifyText();
        assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'support overflow '+locale+' '+width);
        await p.locator('footer nav a[href$="apple-privacy/index.html"]').click();
        await p.waitForURL(home+prefix+'apple-privacy/index.html');
        assert.equal(await p.locator('html').getAttribute('lang'),locale);
        await verifyText();
        assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'privacy overflow '+locale+' '+width);
        const langs=await p.locator('header nav a[hreflang]').evaluateAll(nodes=>nodes.map(a=>[a.hreflang,new URL(a.href).pathname]));
        assert.deepEqual(langs,Object.entries(locales).map(([l,prefix])=>[l,'/'+prefix+'apple-privacy/index.html']));
        await p.locator('footer nav a[href$="native-apps/index.html"]').click();
        await p.waitForURL(home+prefix+'native-apps/index.html');
        await p.locator('#apple-app-support-privacy').waitFor();
        assert.deepEqual(errors,[]);
        await ctx.close();
      }
      console.log(width+'px: EN/ES/PT-BR/FR installer ↔ Apple support ↔ privacy, locale menu, adopted date/source, no horizontal overflow; no media or downloads requested.');
    }
  }finally{
    if(browser)await browser.close();
    server.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
