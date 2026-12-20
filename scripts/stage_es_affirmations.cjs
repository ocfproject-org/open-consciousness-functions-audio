// SPDX-License-Identifier: Apache-2.0
// Staging-only Spanish affirmation projection. Never called by site publication.
const {readFileSync}=require('node:fs');
const {createHash}=require('node:crypto');
const {resolve}=require('node:path');
const englishPath=resolve(process.argv[2] || 'site/assets/js/affirmations-data.js');
const draftPath=resolve(process.argv[3] || 'docs/localization/affirmations-drafts/es.json');
const englishBytes=readFileSync(englishPath), draftBytes=readFileSync(draftPath);
const hash=(b)=>createHash('sha256').update(b).digest('hex');
const sourceSha256=hash(englishBytes), draftSha256=hash(draftBytes);
const sourceGitBlob=createHash('sha1').update('blob '+englishBytes.length+'\0').update(englishBytes).digest('hex');
const sourceRevision='384bf002b7ad2be3205119bfa473e61401039a1b';
if(sourceSha256!=='b2a58a8002829a9e649ad4726bb7d763adf4399a2dae3425b7d620447d1a19c6' ||
   draftSha256!=='166926d45ce786079edc502d0cf6ff6c90d53a0216b352ab808e6b3611fdefd8')
  throw Error('Spanish stage input differs from the pinned source or draft.');
const {categories,lines}=require(englishPath);
const {schema,locale,status,entries,...receipt}=JSON.parse(draftBytes);
if(schema!==1 || locale!=='es' || status!=='draft-not-enabled' ||
    receipt.sourceRevision!==sourceRevision || receipt.sourceGitBlob!==sourceGitBlob ||
    lines.length!==783 || lines.filter(row=>row.archived===true).length!==36 ||
    Object.keys(entries).length!==lines.length || new Set(lines.map(row=>row.id)).size!==lines.length)
  throw Error('Spanish stage provenance or catalog coverage mismatch.');
const projection=lines.map(row=>{
  if(!Object.hasOwn(entries,row.id) || typeof entries[row.id]!=='string' || !entries[row.id].trim() ||
     !Object.hasOwn(categories,row.category)) throw Error('Missing Spanish text or invalid catalog category.');
  return {...row,text:entries[row.id]};
});
process.stdout.write(JSON.stringify({schema,locale,status,sourceRevision,sourceGitBlob,sourceSha256,draftSha256,lines:projection})+'\n');
