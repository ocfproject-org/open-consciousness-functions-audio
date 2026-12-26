/* Source-only Simplified Chinese runtime rehearsal. Translate exact classified display
 * literals in copies of the original site's JavaScript; never change storage
 * keys, schemas, original historical command texts, expressions or media URLs.
 * The final website must still pass its actual five-language browser tests. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const [stage, output, parserPath = 'acorn'] = process.argv.slice(2);
assert(stage && output && !fs.existsSync(output), 'Supply an existing stage and fresh private output.');
const acorn = require(parserPath);
const root = path.resolve(__dirname,'..');
assert(!path.resolve(output).startsWith(root + path.sep), 'Private output must not be inside the repository.');
const inventory = JSON.parse(fs.readFileSync(path.join(root, 'docs/localization/drafts/zh-Hans/staging-ui/zh-Hans-website-runtime-literal-inventory.json'), 'utf8'));
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');

function parse(source) {
  const ast = acorn.parse(source, {ecmaVersion:'latest', sourceType:'script', locations:true});
  const nodes = [], parents = new Map();
  function visit(node, parent, key) {
    if (!node || typeof node !== 'object') return;
    if (parent) parents.set(node,{parent,key});
    if (node.type === 'Literal' && typeof node.value === 'string')
      nodes.push({kind:'literal', value:node.value, node, parent, key});
    if (node.type === 'TemplateElement')
      nodes.push({kind:'template-quasi',value:node.value.cooked,node,parent,key});
    for (const [childKey,val] of Object.entries(node)) {
      if (['loc','start','end'].includes(childKey)) continue;
      if (Array.isArray(val)) val.forEach(x => visit(x,node,childKey));
      else if (val && typeof val === 'object' && val.type) visit(val,node,childKey);
    }
  }
  visit(ast,null,null);
  return {ast,nodes,parents};
}

function risky(x) {
  return x.kind === 'literal' &&
    ((x.parent.type === 'Property' && x.key === 'key') ||
     (x.parent.type === 'BinaryExpression' && ['===','==','!==','!='].includes(x.parent.operator)) ||
     x.parent.type === 'SwitchCase' ||
     (x.parent.type === 'MemberExpression' && x.key === 'property'));
}

function enclosingTemplate(entry, parsed, code) {
  let node=entry.node;
  while (node) {
    if (node.type === 'TemplateLiteral') return code.slice(node.start,node.end);
    node=parsed.parents.get(node)?.parent;
  }
  return '';
}

// Context-reviewed grammatical fragments, including the tiny visible literals
// that the long-string inventory deliberately excluded. Only the specified
// template is eligible; protocol literals elsewhere must remain intact.
function contextual(filename, entry, parsed, code, fallback) {
  const value=entry.value;
  const template=enclosingTemplate(entry,parsed,code);
  if (filename==='affirmations.js' && template.includes("items.length===1?'line':'lines'") && template.includes(' saved ')) {
    if (value===' saved ') return ' ';
    if (value==='line') return '条已保存肯定语';
    if (value==='lines') return '条已保存肯定语';
  }
  if (filename==='docs.js' && template.startsWith('`Playing ')) {
    if (value==='left') return '左';
    if (value==='right') return '右';
  }
  if (filename==='docs.js' && template.startsWith('`Match ') && value===' of ') return ' / ';
  if (filename==='docs.js' && template.startsWith('`${visible.size} of ${matches.length}') && value===' of ') return ' / ';
  if (filename==='docs.js' && template.includes("shown === 1 ? 'function' : 'functions'")) {
    if (value==='function') return '项功能';
    if (value==='functions') return '项功能';
  }
  if (filename==='chains.js' && template.startsWith('`${count} of ${cards.length} chains')) {
    if (value===' of ') return ' / ';
    if (value===' chains') return ' 个组合';
  }
  if (filename==='knowledge-base.js' && entry.parent?.type==='ConditionalExpression' &&
      code.slice(entry.parent.start,entry.parent.end)==='visible === 1 ? " entry" : " entries"') {
    if (value===' entry') return ' 个条目';
    if (value===' entries') return ' 个条目';
  }
  if (filename==='app.js') {
    if (value===' recordings' && (template.startsWith('`${audioItems.length}') ||
        template.startsWith('`${catalogItems.filter('))) return ' 份录音';
    if (value===' for ' && template.startsWith('`Remove ${file.format.toUpperCase()}')) return '：';
    if (template.includes('selection.size === 1') && template.includes('selected')) {
      if (value==='file') return '个文件已选';
      if (value==='files') return '个文件已选';
      if (value===' selected') return '';
    }
    if (template.includes('visible.size === 1') && template.includes('matching session')) {
      if (value===' matching session ') return ' ';
      if (value==='edition') return '个匹配录音版次';
      if (value==='editions') return '个匹配录音版次';
    }
    if (template.includes('nonmatching') && template.includes('edition remains')) {
      if (value===' nonmatching ') return ' ';
      if (value==='edition remains') return '个不匹配录音版次';
      if (value==='editions remain') return '个不匹配录音版次';
      if (value===' available below') return ' 仍可在下方获取';
    }
    if (template.startsWith('`Open ') && template.includes(' download')) {
      if (value==='Open ') return '打开下载链接：';
      if (value===' download') return '';
      if (value===' download for ') return '：';
    }
    if (template.endsWith(' file details`')) {
      if (value==='') return '文件详情：';
      if (value===' file details') return '';
    }
    if (value==='Spoken cue: ' && template.startsWith('`Spoken cue: ')) return '口头提示语：';
  }
  return fallback;
}

function fingerprint(ast) {
  return JSON.stringify(ast, (key,value) => ['loc','start','end','raw'].includes(key) ? undefined : value);
}
function encoded(entry,text) {
  if(entry.kind==='literal') return JSON.stringify(text);
  return text.replace(/\\/g,'\\\\').replace(/`/g,'\\`').replace(/\$\{/g,'\\${');
}

fs.mkdirSync(output,{recursive:true});
const result={scope:'private Simplified Chinese classified runtime rehearsal; no activation',files:{}};
for(const filename of [...new Set(inventory.units.map(x=>x.path))].sort()){
  const canonical=fs.readFileSync(path.join(root,'site/assets/js',filename),'utf8');
  const original=fs.readFileSync(path.join(stage,'assets/js',filename),'utf8');
  const before=parse(canonical);
  const parsed=parse(original);
  const planned=new Map();
  let sourceMatches=0;
  for(const u of inventory.units.filter(x=>x.path===filename)){
    const a=before.nodes.filter(n=>n.kind===u.kind&&n.value===u.source);
    const b=parsed.nodes.filter(n=>n.kind===u.kind&&n.value===u.source);
    assert.equal(a.length,u.occurrences.length,`canonical literal count: ${filename} / ${u.source}`);
    assert.equal(b.length,a.length,`staged literal count: ${filename} / ${u.source}`);
    assert(a.every((x,i)=>x.node.start===u.occurrences[i].start&&x.node.end===u.occurrences[i].end),
           `source literal moved: ${filename} / ${u.source}`);
    sourceMatches+=b.length;
    if(!u.disposition.startsWith('translate')) continue;
    assert.equal(typeof u.translation,'string');
    for(const n of b){
      assert(!risky(n),`Unsafe protocol/key replacement: ${filename} / ${u.source}`);
      planned.set(n,contextual(filename,n,parsed,original,u.translation));
    }
  }
  // Explicit short fragments only inside reviewed display templates.
  for(const n of parsed.nodes){
    if(planned.has(n)) continue;
    const translated=contextual(filename,n,parsed,original,undefined);
    if(translated!==undefined){
      assert(!risky(n),`Unsafe contextual replacement: ${filename} / ${n.value}`);
      planned.set(n,translated);
    }
  }
  let localized=original;
  for(const [n,text] of [...planned].sort((a,b)=>b[0].node.start-a[0].node.start)){
    localized=localized.slice(0,n.node.start)+encoded(n,text)+localized.slice(n.node.end);
    if(n.kind==='literal')n.node.value=text;
    else n.node.value.cooked=text;
  }
  const actual=parse(localized);
  assert.equal(fingerprint(actual.ast),fingerprint(parsed.ast),`Unexpected structural JS change: ${filename}`);
  fs.writeFileSync(path.join(output,filename),localized,{flag:'wx'});
  result.files[filename]={canonicalSha256:sha(canonical),stageSha256:sha(original),localizedSha256:sha(localized),
                          sourceMatches,localizedDisplayOccurrences:planned.size};
}
fs.writeFileSync(path.join(output,'receipt.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(Object.keys(result.files).length+' runtime copies; '+Object.values(result.files).reduce((n,x)=>n+x.localizedDisplayOccurrences,0)+' verified display literal occurrences; all non-display AST structure preserved.');
