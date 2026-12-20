const {test,expect}=require('@playwright/test');
test('inventory residual shared visible chrome',async({page})=>{
 const checks=[
 ['Affirmations','affirmations',null],
 ['My Morning','my-morning',null],
 ['routine','my-morning',['Edit routine','Editar rutina']],
 ['preferences','my-morning',['Preferences','Preferencias']],
 ['backup','my-morning',['Site backup','Copia de seguridad del sitio']]
 ];
 for(const [label,route,control] of checks){
  const samples=[];
  for(const es of [false,true]){
   await page.goto((es?'/_preview-es-learn':'')+'/'+route+'/');
   if(label==='backup')await page.locator('[data-preferences-open]').click();
   if(control)await page.getByText(control[es?1:0],{exact:true}).first().click();
   const root=label==='backup'?page.locator('.preferences-backup'):label==='preferences'?page.locator('#preferences'):label==='routine'?page.locator('[data-morning-routine]'):page.locator('body');
   const raw=await root.innerText();
   samples.push(new Set(raw.split('\n').map(x=>x.trim()).filter(x=>x.length>4&&/[A-Za-z]/.test(x))));
  }
  const overlap=[...samples[0]].filter(x=>samples[1].has(x) && !/OCF-CMD-[A-Z0-9-]+/.test(x) && /\b(the|you|your|and|to|use|help|site|audio|theme|reset|saved|recording|guide|options|note|share|enable|system|format|favorite|backup|edition)\b/i.test(x));
  console.log('RESIDUAL '+label+' '+overlap.length+' '+JSON.stringify(overlap));
  expect(overlap, label).toEqual([]);
 }
});
