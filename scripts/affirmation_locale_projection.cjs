// SPDX-License-Identifier: Apache-2.0
// Private preview generator, not part of the English site build.
const {readFileSync, writeFileSync} = require('node:fs');
const {createHash} = require('node:crypto');
const {resolve} = require('node:path');
const pin = require('./affirmation_locale_preview_pin.json');
const sha256=bytes=>createHash('sha256').update(bytes).digest('hex');
const model = require('../site/assets/js/affirmations-state.js');

function build(locale, draftBytes, labels, sourceBytes) {
  if (!['es','pt-BR'].includes(locale)) throw Error('Unsupported affirmation preview locale.');
  const draft=JSON.parse(draftBytes);
  const sourceGitBlob=createHash('sha1').update('blob '+sourceBytes.length+'\0').update(sourceBytes).digest('hex');
  if (draft.schema!==1 || draft.locale!==locale || draft.status!=='draft-not-enabled' ||
      draft.sourceGitBlob!==sourceGitBlob || sha256(sourceBytes)!==pin.englishSha256)
    throw Error('Affirmation preview source receipt does not match.');
  if (sha256(draftBytes)!==pin.translationSha256[locale])
    throw Error('Affirmation preview translation receipt does not match.');
  const projection={schema:1,locale,entries:draft.entries,categories:labels};
  if (!model.localizedDisplay(locale,projection)) throw Error('Invalid localized affirmation catalog.');
  return projection;
}

if (require.main===module) {
  const [locale,output]=process.argv.slice(2);
  if (!output || !['es','pt-BR'].includes(locale)) throw Error('Specify es or pt-BR and new preview output.');
  const drafts=resolve(__dirname,'../docs/localization/affirmations-drafts');
  const draft=readFileSync(resolve(drafts,locale+'.json'));
  const labels=JSON.parse(readFileSync(resolve(drafts,'category-labels.json')))[locale];
  const canonical=readFileSync(resolve(__dirname,'../site/assets/js/affirmations-data.js'));
  // External JS only; escape script-significant characters even in local previews.
  const json=JSON.stringify(build(locale,draft,labels,canonical)).replaceAll('<','\\u003c');
  writeFileSync(output,'globalThis.ocfAffirmationsLocaleProjection = '+json+';\n',{flag:'wx'});
}
module.exports={build};
