/* Reviewed display-boundary adaptations to the French AST-verified copies.
 * No recorded session identity, storage key, audio URL, preset ID or format
 * policy is changed. This remains a private browser rehearsal. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm');
const [stage,runtime,output,parserPath='acorn']=process.argv.slice(2);
assert(stage&&runtime&&output&&!fs.existsSync(output));
const acorn=require(parserPath);
const root=path.resolve(__dirname,'..');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const text=p=>fs.readFileSync(p,'utf8');
fs.mkdirSync(output);
for(const file of fs.readdirSync(runtime).filter(x=>x.endsWith('.js')))fs.copyFileSync(path.join(runtime,file),path.join(output,file));
const receipt={scope:'private French display adapters',files:{}};
function edit(file,change){
 let code=text(path.join(output,file));
 const before=sha(code);
 const replace=(old,newer,count=1)=>{
  assert.equal(code.split(old).length-1,count,'Reviewed source changed: '+file+' / '+old);
  code=code.split(old).join(newer);
 };
 change(replace);
 vm.compileFunction(code);
 fs.writeFileSync(path.join(output,file),code);
 receipt.files[file]={before,after:sha(code)};
}
edit('app.js',(replace)=>{
 replace('id: fn.function_id || \'preparation-learning\', title: session.title || fn.title,',
  'id: fn.function_id || \'preparation-learning\', title: session.title || fn.title, guideTitle: documentation.byId?.[fn.function_id]?.title || (fn.function_id ? fn.title : "Apprentissage de la préparation"),');
 replace("const page = el('a', item.title);","const page = el('a', item.guideTitle || item.title);");
 replace('`Ouvrir ${item.title} guide`','`Ouvrir le guide de ${item.guideTitle || item.title}`');
 replace("} for ${item.title},", "} pour ${item.title},");
 replace(".normalize('NFKC')",".normalize('NFKD').replace(/\\p{M}/gu,'').replace(/[Œœ]/g,'oe').replace(/[Ææ]/g,'ae')");
 replace(".toLocaleLowerCase('en-US')",".toLocaleLowerCase('fr')");
});
edit('docs.js',(replace)=>{
 replace(".normalize('NFKC')",".normalize('NFKD').replace(/\\p{M}/gu,'').replace(/[Œœ]/g,'oe').replace(/[Ææ]/g,'ae')");
 replace(".toLocaleLowerCase('en-US')",".toLocaleLowerCase('fr')");
 replace(".replace(/^plus\\s+/, '')",".replace(/^(?:plus|active)\\s+/, '')");
});
const share=text(path.join(stage,'staging-share.js'));
let shareFr=share;
for(const [a,b] of Object.entries({'Automatic copying is unavailable. Copy the page link below.':'La copie automatique est indisponible. Copiez le lien ci-dessous.','Link copied.':'Lien copié.'})){
 const needle=JSON.stringify(a).slice(1,-1);
 assert.equal(shareFr.split(needle).length-1,1);
 shareFr=shareFr.replace(needle,b);
}
vm.compileFunction(shareFr);
fs.writeFileSync(path.join(output,'staging-share.js'),shareFr,{flag:'wx'});
receipt.files['staging-share.js']={before:sha(share),after:sha(shareFr)};
const smart=text(path.join(stage,'assets/js/smart-play/player.js'));
const copy=read(path.join(root,'docs/localization/drafts/fr/staging-ui/fr-smart-play-ui.json'));
const ast=acorn.parse(smart,{ecmaVersion:'latest',sourceType:'script'});
const changes=[],seen=new Set();
function walk(n,p,k){
 if(!n||typeof n!=='object')return;
 if(n.type==='Literal'&&typeof n.value==='string'&&Object.hasOwn(copy,n.value)){
  assert(!(p.type==='Property'&&k==='key')&&!(p.type==='BinaryExpression'&&['===','==','!==','!='].includes(p.operator)),'Not a display-only Smart Play string');
  changes.push([n.start,n.end,JSON.stringify(copy[n.value])]);seen.add(n.value);
 }
 for(const [key,v] of Object.entries(n)){
  if(Array.isArray(v))v.forEach(x=>walk(x,n,key));else if(v&&typeof v==='object'&&v.type)walk(v,n,key);
 }
}
walk(ast,null,null);assert.deepEqual([...seen].sort(),Object.keys(copy).sort());
let smartFr=smart;
for(const [a,b,v] of changes.sort((l,r)=>r[0]-l[0]))smartFr=smartFr.slice(0,a)+v+smartFr.slice(b);
for(const [a,b] of [
 ["opts.find(o=>o.control===b.control)?.name||b.control","catalog[b.control]?.[0]||b.control"],
 ["labeled(row.name,select)","labeled(catalog[row.control]?.[0]||row.name,select)"],
]){
 assert.equal(smartFr.split(a).length-1,1);smartFr=smartFr.replace(a,b);
}
assert(smartFr.includes("ocf.smart-play.preferences.v1") &&
       smartFr.includes("const valid=value=>{") &&
       smartFr.includes("Object.hasOwn(modes,mode)") &&
       smartFr.includes("catalog[k].slice(1).includes(value.choices?.[k])"));
vm.compileFunction(smartFr);fs.writeFileSync(path.join(output,'smart-player-fr.js'),smartFr,{flag:'wx'});
receipt.files['smart-player-fr.js']={before:sha(smart),after:sha(smartFr),labels:seen.size};
fs.writeFileSync(path.join(output,'presentation-receipt.json'),JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});
console.log('French guide display/search, share and all 45 Smart Play labels compiled; original recording and settings IDs retained.');
