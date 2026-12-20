const {test,expect}=require('@playwright/test');
const fs=require('node:fs/promises');
const en=require('../site/assets/js/affirmations-data.js');
const pt=require('../docs/localization/affirmations-drafts/pt-BR.json');
const prefix='/_preview-pt-br-install';
const ids=['public:p-639146321c5e181db5f6','public:p-35d040a72a326c071bdf','public:p-1fb175b49f997173b1f1','public:p-07044c99757e54fc5ead'];
const backup=async p=>{await p.locator('[data-preferences-open]').click();await p.getByText('Backup do site',{exact:true}).click();};
test('PT-BR approved text and favorites round trip to English',async({page,browser})=>{
 await page.goto(prefix+'/affirmations/');
 await expect(page.locator('html')).toHaveAttribute('lang','pt-BR');
 await expect(page.getByLabel('Pesquisar afirmações',{exact:true})).toBeVisible();
 for(const id of ids){
  await page.locator('[data-affirmation-search]').fill(pt.entries[id]);
  const row=page.locator('.affirmation-card[data-affirmation-id="'+id+'"]');
  await expect(row.locator('.affirmation-text')).toHaveText(pt.entries[id]);
  await row.locator('.affirmation-heart').click();
 }
 await page.locator('.affirmation-nav a[href="../my-morning/"]').click();
 await expect(page.locator('.morning-affirmation')).toHaveCount(4);
 await backup(page);
 const dl=page.waitForEvent('download'); await page.getByRole('button',{name:'Exportar backup do site'}).click();
 const bytes=await fs.readFile(await(await dl).path());
 expect(JSON.parse(bytes).sections.library.affirmations.favorites.sort()).toEqual([...ids].sort());
 const ctx=await browser.newContext();try{
  const guest=await ctx.newPage();await guest.goto(prefix+'/affirmations/');await backup(guest);
  const input=guest.getByLabel('Importar backup',{exact:false});
  await input.setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{')});
  await expect(guest.getByText('Backup incompatível ou danificado: JSON inválido.',{exact:true})).toBeVisible();
  expect((await guest.evaluate(()=>ocfPrivateLibrary.store.readAffirmations())).favorites).toEqual([]);
  await input.setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:bytes});
  await guest.getByRole('button',{name:'Confirmar importação e mesclar'}).click();
  await guest.goto('/affirmations/');
  for(const id of ids){
   const english=en.lines.find(row=>row.id===id).text;
   await guest.locator('[data-affirmation-search]').fill(english);
   const card=guest.locator('.affirmation-card[data-affirmation-id="'+id+'"]');
   await expect(card.locator('.affirmation-text')).toHaveText(english);
   await expect(card.locator('.affirmation-heart')).toHaveAttribute('aria-pressed','true');
  }
 }finally{await ctx.close();}
});
