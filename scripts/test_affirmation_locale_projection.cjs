// SPDX-License-Identifier: Apache-2.0
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const {resolve}=require('node:path');
const model=require('../site/assets/js/affirmations-state.js');
const {build}=require('./affirmation_locale_projection.cjs');
const drafts=resolve(__dirname,'../docs/localization/affirmations-drafts');
const labels=JSON.parse(readFileSync(resolve(drafts,'category-labels.json')));
const source=readFileSync(resolve(__dirname,'../site/assets/js/affirmations-data.js'));
const negativeDir=process.argv[2];
const english=JSON.stringify(model.data);
assert.equal(model.localizedDisplay(undefined,{}),model.data);
assert.equal(model.localizedDisplay('en-US',{}),model.data);
const expected={
  es:['public:p-a2a3910c16a75dee57f4','Soy la pareja perfecta para mi pareja perfecta.'],
  'pt-BR':['public:p-da4203cc3963c907b426','Minha carreira perfeita está chegando até mim agora.'],
};
for (const locale of ['es','pt-BR']) {
  const draft=readFileSync(resolve(drafts,locale+'.json'));
  const pack=build(locale,draft,labels[locale],source);
  const display=model.localizedDisplay(locale,pack);
  assert.equal(display.lines.length,779);
  assert.equal(display.lines.filter(row=>row.archived).length,36);
  assert.deepEqual(display.lines.map(({text,...row})=>row),model.data.lines.map(({text,...row})=>row));
  assert.ok(new Set(display.lines.map(row=>row.text)).size<display.lines.length);
  const [id,text]=expected[locale];
  assert.equal(display.lines.find(row=>row.id===id).text,text);
  const archived=display.lines.find(row=>row.archived);
  const state={favorites:[id,archived.id],custom:[{id:'custom:97ddc8b8-8eb4-437e-8600-83958ea6ca72',category:'calm',text:'My own words'}]};
  assert.equal(model.validate(state),state);
  assert.equal(state.custom[0].text,'My own words');
  assert.equal(model.localizedDisplay(locale,{...pack,entries:{[id]:text}}),null);
  const searchId='public:p-27fdfd03e09f80d855d6';
  const query=model.searchKey(locale==='es'?'corazon':'coracao',locale);
  const found=display.lines.filter(row=>!row.archived&&model.searchKey(row.text,locale).includes(query));
  assert.ok(found.some(row=>row.id===searchId));
  assert.equal(found.length,5);
  assert.equal(model.searchKey('ÁÉÍÓÚ','en-US'),'áéíóú');
  assert.notEqual(model.searchKey('año','es'),model.searchKey('ano','es'));
  const stale=JSON.parse(draft);
  stale.entries[id]+=' changed wording';
  assert.throws(()=>build(locale,Buffer.from(JSON.stringify(stale)),labels[locale],source),/translation receipt/);
  if (negativeDir) {
    assert.throws(()=>build(locale,readFileSync(resolve(negativeDir,locale+'.json')),labels[locale],source),/translation receipt/);
  }
  assert.throws(()=>build(locale,draft,labels[locale],Buffer.concat([source,Buffer.from('\n')])),/receipt/);
}
assert.equal(JSON.stringify(model.data),english);
console.log('Both complete projections preserve catalog identity, archives, duplicate display words, favorites and exact English data.');
