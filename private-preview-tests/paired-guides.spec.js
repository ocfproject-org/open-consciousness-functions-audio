const {test, expect} = require('@playwright/test');
for (const [prefix,locale,cue] of [['_preview-es-learn','es','ACTIVA TU ENERGÍA'],['_preview-pt-br-install','pt-BR','ATIVE A ENERGIZAÇÃO']]) {
  test(locale+' all 59 handoffs and representative mobile cue',async ({page,request})=>{
    await page.setViewportSize({width:360,height:780});
    await page.goto('/'+prefix+'/functions/');
    const links = await page.locator('main ul a').evaluateAll(es=>es.map(x=>x.href));
    expect(new Set(links).size).toBe(59);
    for(const batch of Array.from({length:6},(_,i)=>links.slice(i*10,(i+1)*10))) {
      await Promise.all(batch.map(async link=>{
        const response=await request.get(link);
        expect(response.ok()).toBeTruthy();
        const body=await response.text();
        expect(body).toContain('<html lang="'+locale+'">');
        expect(body).toContain('noindex,nofollow,noarchive');
        expect(body).toMatch(/id="OCF-CMD-[^"]+"/);
      }));
    }
    await page.locator('a[href="OCF-FND-001/"]').click();
    await expect(page.locator('section h2').first()).toHaveText(cue);
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(360);
  });
}
