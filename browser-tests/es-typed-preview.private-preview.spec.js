const {test,expect}=require('@playwright/test');
const fs=require('node:fs/promises');const {openPreferences,openSiteBackup,closePreferences}=require('./preferences');
test('staged overlay protects both same-text favorites through backup and English switch',async({page,browser})=>{
 const ids=['public:p-e80ef2cef0e74d017e5c','public:p-bdb961a5d38cb0821d1c'];
 const en=require('../site/assets/js/affirmations-data.js'), es=require('../docs/localization/affirmations-drafts/es.json');
 const text=es.entries[ids[0]];expect(text).toBe(es.entries[ids[1]]);
 page.setDefaultTimeout(4500);const card=(p,id)=>p.locator('.affirmation-card[data-affirmation-id="'+id+'"]');
 await page.goto('/_preview-es-learn/affirmations/');await expect(page.locator('[data-affirmation-controls]')).toBeVisible();
 await page.locator('[data-affirmation-search]').fill(text);
 for(const id of ids) {await expect(card(page,id)).toContainText(text);await card(page,id).locator('.affirmation-heart').click();await expect(card(page,id).locator('.affirmation-heart')).toHaveAttribute('aria-pressed','true');}
 await expect(page.getByText('Buscar afirmaciones',{exact:true})).toBeVisible();await expect(page.getByRole('button',{name:'Borrar filtros'})).toBeVisible();await page.locator('.affirmation-nav a[href="../my-morning/"]').click({timeout:3500});await expect(page).toHaveURL(/\/_preview-es-learn\/my-morning\//);await expect(page.locator('.morning-affirmation').filter({hasText:text})).toHaveCount(2);
 await openPreferences(page);await page.getByText('Copia de seguridad del sitio',{exact:true}).click();const dl=page.waitForEvent('download');await page.getByRole('button',{name:'Exportar copia de seguridad del sitio',exact:true}).click();const bytes=await fs.readFile(await(await dl).path());
 expect(JSON.parse(bytes).sections.library.affirmations.favorites.sort()).toEqual([...ids].sort());
 const clean=await browser.newContext();try{
 const guest=await clean.newPage();await guest.goto('/_preview-es-learn/affirmations/');await openPreferences(guest);await guest.getByText('Copia de seguridad del sitio',{exact:true}).click();
 await guest.getByLabel('Importar copia de seguridad',{exact:false}).setInputFiles({name:'synthetic.json',mimeType:'application/json',buffer:bytes});
 await guest.getByRole('button',{name:'Confirmar la importación y combinar los datos'}).click();await closePreferences(guest);await guest.reload();
 expect((await guest.evaluate(()=>window.ocfPrivateLibrary.store.readAffirmations())).favorites.sort()).toEqual([...ids].sort());
 await guest.goto('/affirmations/');for(const id of ids){const row=en.lines.find(x=>x.id===id);await guest.locator('[data-affirmation-search]').fill(row.text);await expect(card(guest,id)).toContainText(row.text);await expect(card(guest,id).locator('.affirmation-heart')).toHaveAttribute('aria-pressed','true');}
 }finally{await clean.close();}
});

test('Spanish routine validation, saved custom cue and malformed backup are usable',async({page})=>{
 await page.goto('/_preview-es-learn/my-morning/');
 await page.getByText('Editar rutina',{exact:true}).click();
 await expect(page.getByLabel('Buscar señales de funciones',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Añadir señal personalizada',exact:true}).click();
 await page.getByRole('button',{name:'Añadir señal personalizada',exact:true}).last().click();
 await expect(page.getByText('Escribe primero una señal personalizada.',{exact:true})).toBeVisible();
 await page.getByLabel('Señal personalizada',{exact:true}).fill('SYNTHETIC: Mi señal alfa.');
 await page.getByRole('button',{name:'Añadir señal personalizada',exact:true}).last().click();
 await expect(page.getByText('Se añadió y guardó la señal personalizada.',{exact:true})).toBeVisible();
 await page.reload();
 await expect(page.locator('.routine-cue').getByText('SYNTHETIC: Mi señal alfa.',{exact:true})).toBeVisible();
 const before=await page.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine().rows);
 await openPreferences(page);
 await page.getByText('Copia de seguridad del sitio',{exact:true}).click();
 await page.getByLabel('Importar copia de seguridad',{exact:false}).setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{')});
 await expect(page.getByText('Copia de seguridad no compatible o dañada: el archivo JSON no es válido.',{exact:true})).toBeVisible();
 expect(await page.evaluate(()=>window.ocfPrivateLibrary.store.readRoutine().rows)).toEqual(before);
});
