/* French display only; historical IDs/original wording and saved portable
 * snapshots are authority in the original shared model, never translated
 * before storage. No public activation or external data transmission. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const [stage,runtime,guideSource,morningSource,output]=process.argv.slice(2);
assert(stage&&runtime&&guideSource&&morningSource&&output&&!fs.existsSync(output));
globalThis.crypto??=crypto.webcrypto;
const root=path.resolve(__dirname,'..');
const draft=path.join(root,'docs/localization/drafts/fr');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const originalsBytes=fs.readFileSync(path.join(root,'scripts/morning_originals.json'));
const history=read(path.join(draft,'historical-morning-cues-candidate.json'));
assert.equal(digest(originalsBytes),history.source.sha256);
const originals=JSON.parse(originalsBytes.toString('utf8')).rows;
const baseline=require(path.resolve(stage,'assets/js/morning-state.js'));
const copy={};
assert.equal(originals.length,65);
assert.equal(Object.keys(baseline.historical).length,65);
assert.deepEqual(Object.keys(history.rows).sort(),originals.map(r=>r.id).sort());
for(const original of originals){
 const source=baseline.historical[original.id];
 assert(source&&source.text===original.text&&source.title===original.title&&source.notation===original.notation&&source.role===original.role);
 const reading=history.rows[original.id].fr;
 assert(reading.title.trim()&&reading.cue.startsWith('Active : '));
 copy[original.id]={title:reading.title,cue:reading.cue,original:original.text};
}
const guideRaw=fs.readFileSync(guideSource);assert.equal(digest(guideRaw),'c92188f1d00f7c421ae56a7638fdee72a137459d4a58c9c72452cd20fbdb0d83');
const guides=JSON.parse(guideRaw.toString('utf8'));
assert.equal(guides.locale,'fr');
const titles=Object.fromEntries(guides.functions.map(row=>[row.function_id,row.title]));
assert.equal(Object.keys(titles).length,59);
const morningRaw=fs.readFileSync(morningSource);
assert.equal(digest(morningRaw),'62e7fbaac46e9f1edf9351d1fc0b50988e6321d5e790802b24ad1533723a84f9');
const morning=JSON.parse(morningRaw.toString('utf8'));
assert.equal(morning.locale,'fr');assert.equal(morning.core_revision,'848b1abd0f5f9f36e91ce0fdfc9eeeefaf8deeb0');
assert.equal(morning.canonical_guide_source,'22e65458a575e0a876a46f5d76b779521f758dc4');
assert.equal(morning.official_originals_localized,false);
const learning=read(path.join(stage,'assets/data/learning.json'));
const learned=require(path.resolve(stage,'assets/js/learned.js'));
const currentGuides={};
let currentCommands=0;
const checks=[];
for(const item of morning.subjects){
 const original=learning.subjects[item.function_id];
 assert(original&&titles[item.function_id]===item.title&&!currentGuides[item.function_id]);
 const eligible=new Map(baseline.commands(original.guide).map(x=>[x.command,x.role]));
 const fields={};
 for(const c of item.commands){
  assert.equal(eligible.get(c.command_id),c.role);
  assert(c.spoken_cue.startsWith('Active ')&&c.display_cue.trim());
  assert(eligible.delete(c.command_id));
  const stem='command.'+c.command_id;
  fields[stem+'.role']=c.role;fields[stem+'.spoken_cue']=c.spoken_cue;fields[stem+'.display_cue']=c.display_cue;
  currentCommands++;
 }
 assert.equal(eligible.size,0,'French current command inventory must be exact.');
 const snapshot={schema:1,fields};
 const guide={commit:morning.core_revision,locale:'fr',snapshot,fingerprint:digest(learned.canonical(snapshot))};
 currentGuides[item.function_id]=guide;
 for(const c of item.commands){
  const row={id:crypto.randomUUID(),kind:'function',subject:item.function_id,command:c.command_id,guide,origin:'current'};
  assert(baseline.eligible(row,learning.subjects));
  checks.push(baseline.verify([row],learning.subjects,learned.validateRecord));
 }
}
assert.equal(Object.keys(currentGuides).length,59);assert.equal(currentCommands,62);
const labels=Object.fromEntries(fs.readFileSync(path.join(draft,'staging-ui/morning-routine-fr-display.tsv'),'utf8').trimEnd().split('\n').map(row=>row.split('\t')));
let script=fs.readFileSync(path.join(runtime,'morning.js'),'utf8');
function replace(old,value,expected=1){
 const count=script.split(old).length-1;
 assert.equal(count,expected,`Unexpected reviewed Morning source: ${old}`);
 script=script.split(old).join(value);
}
replace('const model=window.ocfMorningState;',`const model=window.ocfMorningState;
const historicalReadings=Object.freeze(${JSON.stringify(copy)});
const guideTitles=Object.freeze(${JSON.stringify(titles)});
const currentGuides=Object.freeze(${JSON.stringify(currentGuides)});
const localeLabels=Object.freeze(${JSON.stringify(labels)});
const displayLabel=value=>localeLabels[value]||value;
const historyReading=row=>row.kind==='hplus'&&Object.hasOwn(historicalReadings,row.command)&&historicalReadings[row.command].original===row.text?historicalReadings[row.command]:null;
const historyCue=row=>historyReading(row)?.cue||row.text;
const historyTitle=row=>historyReading(row)?.title||model.historical[row.command].title;
const displayCue=row=>row.kind==='hplus'?historyCue(row):model.cue(row);
const guideTitle=(store,id)=>guideTitles[id]||store.subjects[id].title;`);
replace('model.cue(row)','displayCue(row)',4); // includes definition; restore original fallback below.
replace("const displayCue=row=>row.kind==='hplus'?historyCue(row):displayCue(row);",
        "const displayCue=row=>row.kind==='hplus'?historyCue(row):model.cue(row);");
replace('store.subjects[row.subject].title','guideTitle(store,row.subject)',3);
replace("function offer(subject,guide,origin,group){", "function offer(subject,guide,origin,group){\n   if(origin==='current'&&Object.hasOwn(currentGuides,subject))guide=currentGuides[subject];");
replace('${entry.roleLabel}','${displayLabel(entry.roleLabel)}',3);
replace('${entry.evidenceLabel}','${displayLabel(entry.evidenceLabel)}',3);
replace('${model.historical[row.command].roleLabel}','${displayLabel(model.historical[row.command].roleLabel)}');
replace('${model.historical[row.command].evidenceLabel}','${displayLabel(model.historical[row.command].evidenceLabel)}');
replace('${model.historical[row.command].title} — ${row.text}',
        '${historyTitle(row)} — ${historyCue(row)} (original en anglais : ${row.text})');
replace("const c=hp?{text:row.text,role:'activation'}","const c=hp?{text:historyCue(row),role:'activation'}");
replace('title=hp?model.historical[row.command].title:guideTitle(store,row.subject)',
        'title=hp?historyTitle(row):guideTitle(store,row.subject)');
replace('${entry.notation} ${displayLabel(entry.roleLabel)} ${entry.legacyCommand} ${displayLabel(entry.evidenceLabel)}',
        '${entry.title} ${entry.text} ${entry.notation} ${displayLabel(entry.roleLabel)} ${entry.legacyCommand} ${displayLabel(entry.evidenceLabel)}');
replace('const normalize=model.searchText;', "const normalize=value=>model.searchText(String(value).replace(/[Œœ]/g,'oe').replace(/[Ææ]/g,'ae'));");
replace('${c.role}; ${row.command};','${displayLabel(c.role)}; ${row.command};');
replace('${entry.notation} · ${displayLabel(entry.evidenceLabel)}. ${entry.reference}',
        '${entry.notation} · ${displayLabel(entry.evidenceLabel)}. ${entry.reference}. Lecture française provisoire OCF : ${historyCue(row)}. Original en anglais : ${row.text}');
replace('${entry.title} · ${displayLabel(entry.roleLabel)}','${historyTitle(row)} · ${displayLabel(entry.roleLabel)}');
assert(script.includes("kind:'hplus',command,text:entry.text"),'Do not change the offered historical row, only display.');
assert(script.includes('candidate,original,epoch'),'Preserve original transactional storage intent.');
assert(script.includes("offer(r.subject,r.guide,'learned'"),'Learned source snapshot remains unmodified.');
const englishSource=fs.readFileSync(path.join(stage,'assets/js/affirmations-data.js'));
const english=require(path.resolve(stage,'assets/js/affirmations-data.js'));
const aff=read(path.join(root,'docs/localization/affirmations-drafts/fr.json'));
const display=read(path.join(draft,'staging-ui/fr-affirmation-display.json')).fr;
const gitBlob=crypto.createHash('sha1').update('blob '+englishSource.length+'\0').update(englishSource).digest('hex');
assert.equal(aff.sourceGitBlob,gitBlob);
assert.equal(english.lines.length,783);
assert.deepEqual(Object.keys(aff.entries).sort(),english.lines.map(x=>x.id).sort());
assert.deepEqual(Object.keys(display.categories).sort(),Object.keys(english.categories).sort());
const localized={categories:display.categories,lines:english.lines.map(row=>({...row,text:aff.entries[row.id]}))};
assert.deepEqual(localized.lines.map(({text,...row})=>row),english.lines.map(({text,...row})=>row));
assert(localized.lines.every(row=>typeof row.text==='string'&&row.text.trim()));
// Exact public text/data copy with the same module/browser interface. Archive
// status, stable IDs and storage schema survive unchanged.
const overlay={locale:'fr',status:'draft-not-enabled',...localized};
const dataJs='/* French presentation overlay, never the canonical storage model. */\n((root)=>{const data='+JSON.stringify(overlay)+';if(typeof module!=="undefined"&&module.exports)module.exports=data;else root.ocfStagedFrenchAffirmations=data;})(globalThis);\n';
let affirmationScript=fs.readFileSync(path.join(runtime,'affirmations.js'),'utf8');
function affirmationReplace(old,newer,count=1){
 assert.equal(affirmationScript.split(old).length-1,count,'Affirmation presentation source changed: '+old);
 affirmationScript=affirmationScript.split(old).join(newer);
}
affirmationReplace('const model=window.ocfAffirmationsState, data=model.data;',`const model=window.ocfAffirmationsState, data=model.data;
  const pack=window.ocfStagedFrenchAffirmations;
  if(!pack||document.documentElement.lang!=='fr'||pack.locale!=='fr'||pack.status!=='draft-not-enabled'||!Array.isArray(pack.lines)||pack.lines.length!==data.lines.length)throw Error('Traduction française des affirmations non vérifiée.');
  const keys=Object.keys(data.categories);
  if(!pack.categories||Object.keys(pack.categories).length!==keys.length||keys.some(key=>!Object.hasOwn(pack.categories,key)||typeof pack.categories[key]!=='string'||!pack.categories[key].trim()))throw Error('Catégories françaises non vérifiées.');
  const categories=pack.categories;
  const displayLines=data.lines.map((row,i)=>{
    const local=pack.lines[i];
    if(!local||local.id!==row.id||local.category!==row.category||local.archived!==row.archived||local.subtopic!==row.subtopic||typeof local.text!=='string'||!local.text.trim()||local.text.length>1000)throw Error('Affirmation française non vérifiée.');
    return {...row,text:local.text};
  });`);
affirmationReplace('Object.entries(data.categories)','Object.entries(categories)');
affirmationReplace('data.categories[item.category]','categories[item.category]',4);
affirmationReplace('[...data.lines,...current.custom]:[...current.custom,...data.lines]','[...displayLines,...current.custom]:[...current.custom,...displayLines]');
affirmationReplace('const candidates=morning?', 'const candidates=morning?');
affirmationReplace('`Favorite: ${item.text}`','`Favori : ${item.text}`');
affirmationReplace('`Edit: ${item.text}`','`Modifier : ${item.text}`');
affirmationReplace('`Remove: ${item.text}`','`Retirer : ${item.text}`');
affirmationScript=dataJs+affirmationScript;
Promise.all(checks).then(()=>{
fs.mkdirSync(output,{recursive:true});
fs.writeFileSync(path.join(output,'morning-fr.js'),script,{flag:'wx'});
fs.writeFileSync(path.join(output,'fr-affirmations-display.js'),dataJs,{flag:'wx'});
fs.writeFileSync(path.join(output,'affirmations-fr.js'),affirmationScript,{flag:'wx'});
require('node:vm').compileFunction(script);
require('node:vm').compileFunction(affirmationScript);
const rendered=require(path.resolve(output,'fr-affirmations-display.js'));
assert.equal(rendered.lines.length,783);
assert.deepEqual(rendered.lines.map(x=>x.id),english.lines.map(x=>x.id));
fs.writeFileSync(path.join(output,'receipt.json'),JSON.stringify({scope:'private French display-only practice rehearsal',historical:65,affirmations:783,guideTitles:59,currentCommands:62,originalHistoricalSha256:digest(originalsBytes),originalAffirmationsGitBlob:gitBlob,files:{'morning-fr.js':digest(script),'fr-affirmations-display.js':digest(dataJs),'affirmations-fr.js':digest(affirmationScript)}},null,2)+'\n');
console.log('65 historical French readings without mutating original command rows; 783 exact affirmations, 59 guides, 62 verified French current-only command snapshots.');
}).catch(error=>{console.error(error);process.exitCode=1;});
