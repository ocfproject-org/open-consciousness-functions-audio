const {test,expect}=require('@playwright/test');
const {openPreferences,closePreferences,selectPreference}=require('./preferences');
const KEY='ocf-learned:v1';
const settings={schema:1,kind:'ocf-site-preferences',theme:'black',edition:'0.1.0',format:'flac'};
async function openBackup(page){await openPreferences(page);const panel=page.locator('.preferences-backup');if(await panel.getAttribute('open')===null)await panel.locator('summary').click();return panel;}
async function load(page,value){const panel=await openBackup(page);await panel.getByLabel('Import backup',{exact:false}).setInputFiles({name:'settings.json',mimeType:'application/json',buffer:Buffer.from(typeof value==='string'?value:JSON.stringify(value))});return panel;}
test('settings backup previews and confirms three preferences without progress, URLs or transient state',async({page})=>{
 const writes=[];page.on('request',r=>{if(!['GET','HEAD'].includes(r.method()))writes.push(r.url());});
 await page.goto('/functions/OCF-AUT-001/');await expect(page.locator('.preferences-backup').filter({hasText:'Saved items'})).toBeAttached();
 await page.evaluate(key=>localStorage.setItem('synthetic-private','private URL and playback values'),KEY);
 let panel=await load(page,settings);await expect(panel).toContainText('Preview: theme black');await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('latest');
 await panel.getByRole('button',{name:'Cancel import'}).click();await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('latest');
 panel=await load(page,settings);await panel.getByRole('button',{name:'Confirm import and merge'}).click();await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('0.1.0');await expect(page.getByLabel('Audio format',{exact:true})).toHaveValue('flac');await expect(page.locator('html')).toHaveAttribute('data-theme','black');expect(await page.evaluate(key=>localStorage.getItem(key),KEY)).toBeNull();
 const waiting=page.waitForEvent('download');await panel.getByRole('button',{name:'Export site backup'}).click();const download=await waiting;const text=await require('node:fs/promises').readFile(await download.path(),'utf8');expect(JSON.parse(text).sections.settings).toEqual(settings);expect(text).not.toMatch(/private URL|playback|http/);
 await closePreferences(page);await page.reload();await openPreferences(page);await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('0.1.0');await expect(page.getByLabel('Audio format',{exact:true})).toHaveValue('flac');expect(writes).toEqual([]);
});
test('settings validation is strict; close cancels import; Latest is preserved as a choice',async({page})=>{
 await page.goto('/');
 for(const value of ['{',{...settings,schema:2},{...settings,edition:'9.9.9'},{...settings,format:'wav'},{...settings,tracking:true},' '.repeat(16385)]){const panel=await load(page,value);await expect(panel.getByRole('button',{name:'Confirm import and merge'})).toBeHidden();await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('latest');}
 await load(page,settings);await page.keyboard.press('Escape');const panel=await openBackup(page);await expect(panel.getByRole('button',{name:'Confirm import and merge'})).toBeHidden();
 await load(page,{...settings,edition:'latest'});await panel.getByRole('button',{name:'Confirm import and merge'}).click();await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('latest');
});
test('mobile settings backup stays in Preferences and never appears in the learned popup',async({page})=>{
 await page.setViewportSize({width:390,height:844});await page.goto('/functions/OCF-AUT-001/');const panel=await load(page,settings);await panel.scrollIntoViewIfNeeded();await page.screenshot({path:'browser-artifacts/integrated-settings-backup-390.png'});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);await page.keyboard.press('Escape');
 await page.locator('.learned-panel').getByRole('button',{name:/^Learned:/}).click();await expect(page.locator('#mark-learned-dialog')).not.toContainText(/Import|Export|backup/);await page.keyboard.press('Escape');await expect(page.locator('.learned-panel').getByRole('button',{name:/^Learned:/})).toBeFocused();
});
test('settings import preserves existing private marks and works with unavailable local storage',async({page,context})=>{
 await page.goto('/functions/OCF-AUT-001/');await expect(page.locator('.preferences-backup')).toBeAttached();
 await page.locator('.learned-panel').getByRole('button',{name:/^Favorite:/}).click();await page.locator('.learned-panel').getByRole('button',{name:/^Learned:/}).click();await page.getByRole('button',{name:'Save learned version'}).click();
 const read=()=>page.evaluate(key=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith(key)).map(k=>[k,localStorage[k]])),KEY);const before=await read();const panel=await load(page,settings);await panel.getByRole('button',{name:'Confirm import and merge'}).click();expect(await read()).toEqual(before);
 const other=await context.newPage();await other.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw Error('blocked');}}));await other.goto('/');const blocked=await load(other,{...settings,edition:'latest'});await blocked.getByRole('button',{name:'Confirm import and merge'}).click();await expect(other.locator('html')).toHaveAttribute('data-theme','black');await expect(other.getByLabel('Audio format',{exact:true})).toHaveValue('flac');await expect(blocked).toContainText('Browser storage availability');await other.close();
});

const smartKey='ocf.smart-play.preferences.v1';
const sessionKey=smartKey+'.session.';
const smart={kind:'ocf-smart-play-preferences',schema:1,default:{mode:'advanced',choices:{relaxation:'short'}},sessions:{'ocf-aut-001-030':{mode:'experienced',choices:{}}}};
const combined=sections=>({kind:'ocf-site-backup',schema:1,sections});
const getDownload=async(page,panel)=>{
 const waiting=page.waitForEvent('download');await panel.getByRole('button',{name:'Export site backup',exact:true}).click();
 const file=await waiting;return {name:file.suggestedFilename(),text:await require('node:fs/promises').readFile(await file.path(),'utf8')};
};
test('375px full backup exports one file and restores all three scopes into an independent browser',async({page,browser},testInfo)=>{
 await page.setViewportSize({width:375,height:812});
 const writes=[];page.on('request',r=>{if(!['GET','HEAD'].includes(r.method()))writes.push(r.url());});
 await page.goto('/functions/OCF-AUT-001/');await expect(page.locator('.personal-settings')).toBeAttached();
 await page.locator('.learned-panel').getByRole('button',{name:/^Favorite:/}).click();
 await page.locator('.learned-panel').getByRole('button',{name:/^Learned:/}).click();
 await page.getByRole('button',{name:'Save learned version'}).click();
 await page.evaluate(async({smartKey,sessionKey,smart})=>{
   localStorage.setItem(smartKey,JSON.stringify(smart.default));
   for(const [id,setting] of Object.entries(smart.sessions))localStorage.setItem(sessionKey+id,JSON.stringify(setting));
   localStorage.setItem(sessionKey+'label.ocf-aut-001-030','Excluded display label');
   localStorage.setItem('synthetic-private','Excluded transient URL');
   const s=window.ocfPrivateLibrary.store,epoch=s.enableManual().epoch;
   const row={id:'custom:10000000-0000-0000-0000-000000000001',text:'Synthetic personal café 🌱',category:'calm'};
   s.saveCustom(row,null,epoch);s.favoriteAffirmation(row.id,true,epoch);
   await s.saveRoutine([{id:'40000000-0000-0000-0000-000000000001',kind:'custom',text:'Synthetic morning cue'}],s.readRoutine(),epoch);
 },{smartKey,sessionKey,smart});
 let panel=await load(page,settings);await panel.getByRole('button',{name:'Confirm import and merge'}).click();
 await expect(panel.getByRole('checkbox')).toHaveCount(3);
 for(const box of await panel.getByRole('checkbox').all())await expect(box).toBeChecked();
 await expect(page.locator('#preferences').getByRole('button',{name:/^Export /})).toHaveCount(1);
 expect(await panel.evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true);
 await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
 const violations=await page.evaluate(async()=> (await axe.run(document.querySelector('#preferences'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations);
 expect(violations).toEqual([]);
 const full=await getDownload(page,panel), data=JSON.parse(full.text);
 expect(full.name).toBe('ocf-site-backup-v1.json');
 await testInfo.attach('synthetic-unified-site-backup', {body:full.text,contentType:'application/json'});
 expect(data).toEqual(combined({settings,smartPlay:smart,library:data.sections.library}));
 expect(data.sections.library.records).toHaveLength(1);
 expect(data.sections.library.flags).toEqual([{subject:'OCF-AUT-001',kind:'favorite'}]);
 expect(data.sections.library.affirmations.custom[0].text).toBe('Synthetic personal café 🌱');
 expect(data.sections.library.routine).toHaveLength(1);
 expect(full.text).not.toContain('Excluded');
 expect(writes).toEqual([]);
 const context=await browser.newContext({viewport:{width:375,height:812}});
 try {
  const guest=await context.newPage();await guest.goto('/');await expect(guest.locator('.personal-settings')).toBeAttached();
  panel=await load(guest,full.text);
  await expect(panel).toContainText('Validated. Nothing changes until you confirm.');
  expect(await guest.evaluate(key=>localStorage.getItem(key),smartKey)).toBeNull();
  expect(await guest.evaluate(()=>window.ocfPrivateLibrary.store.read())).toEqual([]);
  await panel.getByRole('button',{name:'Confirm import and merge'}).click();
  await expect(panel).toContainText('Smart Play defaults and included sessions restored.');
  await expect(guest.locator('html')).toHaveAttribute('data-theme','black');
  await expect(guest.getByLabel('Audio edition',{exact:true})).toHaveValue('0.1.0');
  await expect(guest.getByLabel('Audio format',{exact:true})).toHaveValue('flac');
  const roundtrip=await getDownload(guest,panel);expect(JSON.parse(roundtrip.text)).toEqual(data);
 } finally {await context.close();}
});
test('mixed invalid files cannot write any scope; omitted scopes and unrelated saved sessions persist',async({page})=>{
 await page.goto('/');await expect(page.locator('.personal-settings')).toBeAttached();
 const other='ocf-bod-003-030';
 await page.evaluate(({sessionKey,other})=>localStorage.setItem(sessionKey+other,JSON.stringify({mode:'full',choices:{}})),{sessionKey,other});
 const snapshot=()=>page.evaluate(()=>({...localStorage}));
 const before=await snapshot();
 for(const value of [
  combined({settings,smartPlay:smart,library:{schema:99,records:[]}}),
  combined({settings,smartPlay:{...smart,sessions:{'not:a:session':smart.default}},library:{schema:1,records:[]}}),
  combined({settings:{...settings,format:'wav'},smartPlay:smart,library:{schema:1,records:[]}}),
  combined({settings,unknown:{}})
 ]){
   const panel=await load(page,value);await expect(panel.getByRole('status')).toContainText(/invalid|corrupt/i);
   await expect(panel.getByRole('button',{name:'Confirm import and merge'})).toBeHidden();
   expect(await snapshot()).toEqual(before);
 }
 // The previous standalone Smart Play file still imports without touching theme or the library.
 const panel=await load(page,smart);await panel.getByRole('button',{name:'Confirm import and merge'}).click();
 await expect(panel).toContainText('Smart Play defaults and included sessions restored.');
 expect(await page.evaluate(key=>localStorage.getItem(key),KEY)).toBeNull();
 expect(await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),sessionKey+other)).toEqual({mode:'full',choices:{}});
 await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('latest');
 await panel.getByRole('checkbox',{name:/^Saved items/}).uncheck();
 let selected=await getDownload(page,panel);expect(Object.keys(JSON.parse(selected.text).sections).sort()).toEqual(['settings','smartPlay']);
 await panel.getByRole('checkbox',{name:'Site and audio preferences',exact:true}).uncheck();
 selected=await getDownload(page,panel);expect(selected.name).toBe('ocf-smart-play-settings.json');expect(JSON.parse(selected.text).kind).toBe('ocf-smart-play-preferences');
 await panel.getByRole('checkbox',{name:'Smart Play settings',exact:true}).uncheck();
 await expect(panel.getByRole('button',{name:'Export site backup'})).toBeDisabled();
});

test('storage failure after a valid review reports applied scopes, not a complete restore',async({page})=>{
 await page.goto('/');await expect(page.locator('.personal-settings')).toBeAttached();
 const original={mode:'experienced',choices:{}};
 await page.evaluate(({smartKey,sessionKey,original})=>{
   localStorage.setItem(smartKey,JSON.stringify(original));
   const set=Storage.prototype.setItem;
   Storage.prototype.setItem=function(key,value){
      if(key===sessionKey+'ocf-aut-001-030')throw new DOMException('Synthetic quota failure','QuotaExceededError');
      return set.call(this,key,value);
   };
 },{smartKey,sessionKey,original});
 const library={schema:2,records:[],flags:[{subject:'OCF-AUT-001',kind:'todo'}]};
 const panel=await load(page,combined({settings,smartPlay:smart,library}));
 await expect(panel).toContainText('Validated. Nothing changes until you confirm.');
 await panel.getByRole('button',{name:'Confirm import and merge'}).click();
 await expect(panel).toContainText('personal marks merged');
 await expect(panel).toContainText('Browser storage could not save the Smart Play settings');
 await expect(panel).not.toContainText('Site settings applied');
 expect(await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),smartKey)).toEqual(original);
 expect(await page.evaluate(()=>window.ocfPrivateLibrary.store.readFlags())).toEqual(library.flags);
 await expect(page.getByLabel('Audio edition',{exact:true})).toHaveValue('latest');
});
