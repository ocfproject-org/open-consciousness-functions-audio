const {test,expect}=require('@playwright/test');

test('an accent-free guide query keeps the original recording identity',async({page})=>{
 const id='OCF-BOD-010';
 await page.route('**/documentation-index.json', async route=>{
  const response=await route.fetch();
  const body=await response.json();
  const target=body.functions.find(row=>row.function_id===id);
  target.title='Concentración';
  const rival=body.functions.find(row=>row.function_id==='OCF-BOD-011');
  rival.description+=' concentracion';
  await route.fulfill({response,json:body});
 });
 await page.goto('/functions/');
 const input=page.locator('#search');
 await expect(input).toBeEnabled();
 await input.fill('Nutricia');
 const first=page.locator('.session-card:visible').first();
 await expect(first.locator('h3')).toHaveText('Nutricia');
 const before=await first.evaluate(card=>({
  title:card.querySelector('h3').textContent,
  edition:card.dataset.edition,
  link:card.querySelector('h3 a')?.getAttribute('href'),
  cues:card.querySelector('.session-cues')?.textContent,
  files:Array.from(card.querySelectorAll('a[href]'),a=>a.getAttribute('href')),
 }));
 expect(before.cues).toContain('Plus Food Less');
 for(const query of ['concentracion','Concentración','Concentracio\u0301n']){
  await input.fill(query);
  await expect(first.locator('h3')).toHaveText('Nutricia');
  expect(await first.evaluate(card=>({
   title:card.querySelector('h3').textContent,
   edition:card.dataset.edition,
   link:card.querySelector('h3 a')?.getAttribute('href'),
   cues:card.querySelector('.session-cues')?.textContent,
   files:Array.from(card.querySelectorAll('a[href]'),a=>a.getAttribute('href')),
  }))).toEqual(before);
 }
});
