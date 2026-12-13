const assert = require('assert');
const {safeURL, entries, normalizeSearch, filterEntries, downloadActionName, downloadList, supportedCatalog} = require('../site/assets/js/app.js');
assert.strictEqual(safeURL('javascript:alert(1)'), null);
assert.strictEqual(safeURL('https://user:pass@example.com/file'), null);
assert.strictEqual(safeURL('file:///private'), null);
const asset = {asset_id: 'a', format: 'mp3', filename: 'Example.mp3', sha256: 'a'.repeat(64), download_url: 'https://example.com/Example.mp3'};
const catalog = {releases: [{version:'1.0', date:'2026-01-01', release_url:'https://example.com/release', functions:[{function_id:'OCF-FND-001', title:'Example', sessions:[{locale:'en-US', voice_id:'voice-a', voice_name:'Example Voice', assets:[asset]}]}], preparations:[{title:'Preparation Learning', sessions:[{locale:'en-US', voice_id:'voice-a', assets:[asset]}]}]}]};
const rows = entries(catalog);
assert.strictEqual(rows.length, 2);
assert.strictEqual(rows[0].id, 'preparation-learning');
assert.strictEqual(filterEntries(rows, 'EXAMPLE', '', '', 'en-US', 'voice-a').length, 1);
assert.equal(normalizeSearch('  ＰＬＵＳ---RELAX  '), 'plus relax');
assert.strictEqual(filterEntries([{...rows[0], title: 'Relax', searchText: 'Plus Relax'}], ' Plus   Relax ', '', '', '', '').length, 1);
assert.strictEqual(filterEntries([{...rows[0], title: 'Relax', searchText: 'Plus Relax'}], 'PLUS-RELAX', '', '', '', '').length, 1);
assert.strictEqual(filterEntries(rows, '', '', '', 'fr-FR', '').length, 0);
assert.strictEqual(filterEntries(rows, 'OCF-FND-001', '', '', '', '').length, 1);
assert(downloadList([asset]).includes(asset.sha256));
assert(downloadList([asset]).includes(asset.download_url));
assert(supportedCatalog({schema_version: 3, releases: []}));
assert(supportedCatalog({schema_version: 2, releases: []}));
assert.strictEqual(supportedCatalog({schema_version: 4, releases: []}), false);
assert.strictEqual(supportedCatalog({schema_version: 3, releases: {}}), false);
for (const title of ['Relax', 'Brain Flow']) {
  for (const format of ['mp3', 'flac']) {
    const name = downloadActionName('Download', format, {title, locale: 'en-US', voice: 'Mike Original Voice', edition: '0.1.0'});
    assert.match(name, new RegExp(`Download ${format.toUpperCase()} for ${title}, en-US, Mike Original Voice, edition 0\\.1\\.0`));
  }
}
const currentStrongQuick = {id: 'OCF-PRF-006', title: 'Strong-Quick', description: '', searchText: 'Plus Strong Quick'};
const currentInnerPower = {id: 'OCF-PRF-002', title: 'Inner Power', description: '', searchText: 'Plus Inner Power'};
assert.deepEqual(filterEntries([currentStrongQuick, currentInnerPower], 'PLUS-STRONG', '', '', '', '').map(x => x.id), ['OCF-PRF-006']);
assert.deepEqual(filterEntries([{...rows[0], categories: ['focus']}], '', 'focus', '', '', '').length, 1);
assert.deepEqual(filterEntries([{...rows[0], assets: []}], '', '', 'no', '', '').length, 1);
const completeDirectory = entries(catalog, {byId: {
  'OCF-FND-001': {title: 'Example', description: 'Guide', searchText: 'focus cue', category: 'focus', categories: ['focus']},
  'OCF-FND-002': {title: 'Guide only', description: 'No recording', searchText: '', category: 'body', categories: ['body']},
}});
assert.strictEqual(completeDirectory.length, 3);
assert.deepEqual(filterEntries(completeDirectory, '', 'body', 'no', '', '').map(item => item.id), ['OCF-FND-002']);
console.log('Catalog logic: 26 assertions passed');
const editions = [{...rows[1], edition: '0.1.0'}, {...rows[1], edition: '0.2.0'}, {...rows[1], edition: '', assets: []}];
assert.deepEqual(filterEntries(editions, '', '', '', '', '', '0.2.0'), [editions[1], editions[2]]);
assert.deepEqual(filterEntries(editions, '', '', '', '', '', '0.1.0'), [editions[0], editions[2]]);
assert.deepEqual(filterEntries(editions, '', '', '', '', '', ''), editions);
assert.deepEqual(filterEntries(editions, '', '', 'yes', '', '', '0.2.0'), [editions[1]]);
console.log('Edition filtering: 4 assertions passed');
const {rankEntries}=require('../site/assets/js/app.js');
const candidates=[
 {id:'options',title:'Options',cues:['Plus Options'],description:'Manifest possibilities',searchText:'',assets:[],categories:[]},
 {id:'prefix',title:'Manifesting',cues:[],description:'',searchText:'',assets:[],categories:[]},
 {id:'manifest',title:'Manifest',cues:['Plus Manifest'],description:'',searchText:'',assets:[],categories:[]},
];
for(const query of ['Manifest','PLUS—MANIFEST','ＭＡＮＩＦＥＳＴ','Manfiest'])assert.equal(rankEntries(candidates,query).matches[0].id,'manifest');
assert.deepEqual(rankEntries(candidates,'Manifest').matches.map(x=>x.id),['manifest','prefix','options']);
assert.equal(rankEntries(candidates,'Manfiest').fuzzy,true);
assert.deepEqual(rankEntries(candidates,'').matches,candidates);
assert.equal(rankEntries(candidates,'x'.repeat(1000)).matches.length,0);
console.log('Browse ranking: exact/current cue/prefix before description, Unicode, shorthand, typo fallback and restoration passed');

const {entries: withGuideTitles, rankEntries: stagedRank, filterEntries: stagedFilter}
  = require('./staged_browse_client.cjs').stagedModule('app.js');
const baseCatalog = {releases: [{tag: 'audio-fixture', version: '0.0.0', functions: [{
  function_id: 'OCF-BOD-010', title: 'Nutricia',
  sessions: [{title: 'Nutricia (original)', locale: 'en-US', voice_id: 'fixture', voice_name: 'Fixture Voice',
    assets: [{asset_id: 'a1', format: 'mp3', download_url: 'https://example.org/exact.mp3', sha256: 'a'.repeat(64)}]}],
}]}]};
const original = withGuideTitles(baseCatalog)[0];
const bilingual = withGuideTitles(baseCatalog, {byId: {'OCF-BOD-010': {
  title:'Concentración', locale:'es', cues:['Activa Nutrición Precisa'],
}}});
for (const key of ['id','releaseTag','edition','locale','voiceId','voice','title','href','assets']) {
  assert.deepEqual(bilingual[0][key], original[key]);
}
assert.deepEqual(bilingual[0].guideCues,['Activa Nutrición Precisa']);
assert.equal(bilingual[0].guideLocale,'es');
assert.equal(bilingual[0].recordedCues,undefined);
const rival = {...bilingual[0], title: 'Guide only', guideTitle: '', guideCues: [],
  description: 'Some words Activa Nutricion Precisa in a description', id: 'alternate'};
for (const term of ['concentracion','Concentración','Nutricia (original)','Activa Nutrición Precisa','Activa Nutricion Precisa']) {
  const result = stagedRank([rival, ...bilingual], term);
  assert.equal(result.matches[0].id, 'OCF-BOD-010');
  assert.equal(result.fuzzy, false);
}
assert.equal(stagedFilter(bilingual,'','','','es','','').length,0);
assert.equal(stagedFilter(bilingual,'Activa Nutricion Precisa','','yes','en-US','fixture','0.0.0').length,1);
console.log('Staged Browse labels and ranks translated guide cues while retaining exact English playback identity');
