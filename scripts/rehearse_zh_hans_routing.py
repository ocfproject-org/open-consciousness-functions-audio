"""Disposable five-locale route proof, source baseline preserved exactly."""
from pathlib import Path
from hashlib import sha256
from html import escape
from lxml import html,etree
import re,json,shutil,sys
TAG='zh-Hans';PREFIX='zh-hans'
BASES={'en-US':'','es':'es','pt-BR':'pt-br','fr':'fr'}
NAMES={'en-US':'English','es':'Español','pt-BR':'Português (Brasil)','fr':'Français',TAG:'简体中文'}
ATTR=re.compile(rb'\bdata-locale-config=(["\'])(?P<value>.*?)\1')
ROUTE_JS='staging-language.js'
PREP_JS='preparation-section-language.js'
def parse(raw):return html.document_fromstring(raw,parser=html.HTMLParser(encoding='utf-8'))
def one(x):assert len(x)==1,len(x); return x[0]
def config(d):return json.loads(one(d.xpath('//head/script[@data-locale-config]')).get('data-locale-config'))
def targets(suffix):
 return {tag:'/'+(prefix+'/' if prefix else '')+suffix for tag,prefix in BASES.items()}
def expected_add(c,suffix):
 c['targets'][TAG]='/zh-hans/'+suffix
 c['locales'][TAG]={'home':'/zh-hans/','browserBases':['zh']}
 if 'sections' in c:c['sections']['preparation.transcript']['anchors'][TAG]='guion-zh-hans'
 return c
def verify(d,tag,expected):
 c=config(d);assert c['current']==tag and c['targets']==expected and set(c['locales'])==set(expected)
 nav=one(d.xpath("//*[@id='ocf-staging-language']"))
 assert [o.get('value') for o in nav.xpath('.//select/option')]==['auto',*expected]
 assert {n.get('lang'):n.get('href') for n in nav.xpath('.//noscript/a')}==expected
 return c
def old_route(raw,tag,suffix):
 original=verify(parse(raw),tag,targets(suffix))
 c=expected_add(original,suffix)
 m=one(list(ATTR.finditer(raw)));v=escape(json.dumps(c,ensure_ascii=False,separators=(',',':')),quote=True).encode()
 body=raw[:m.start('value')]+v+raw[m.end('value'):]
 opt='<option value="zh-Hans" lang="zh-Hans">简体中文</option>'.encode()
 link=f'<a href="{c["targets"][TAG]}" lang="zh-Hans">简体中文</a>'.encode()
 select=one(list(re.finditer(rb'</select>(?=</label><button[^>]*>[^<]*</button></form><noscript>)',body)))
 body=body[:select.start()]+opt+body[select.start():]
 end=one(list(re.finditer(rb'<a\b(?=[^>]*\blang="fr")(?=[^>]*\bhref="'+re.escape(c['targets']['fr'].encode())+rb'")[^>]*>[^<]*</a>(?=</noscript>)',body)))
 body=body[:end.end()]+link+body[end.end():]
 # Replace exactly the verified route script with a private five-locale copy
 # that discriminates Simplified from explicit Traditional Chinese tags.
 old=PREP_JS if 'sections' in c else ROUTE_JS
 new=old.replace('.js','-zh-hans.js')
 needle=('/'+old+'?v=').encode();newneedle=('/'+new+'?v=').encode()
 assert body.count(needle)==1
 body=body.replace(needle,newneedle,1)
 restored=body.replace(opt,b'',1).replace(link,b'',1).replace(newneedle,needle,1)
 mm=one(list(ATTR.finditer(restored)))
 assert restored[:mm.start('value')]+m['value']+restored[mm.end('value'):]==raw
 verify(parse(body),tag,c['targets'])
 return body,c
def new_route(raw,oldraw,suffix):
 d=parse(raw);old=config(parse(oldraw));c=expected_add(old,suffix);c['current']=TAG
 script=one(d.xpath('//head/script[@data-locale-config]'))
 script.set('data-locale-config',json.dumps(c,ensure_ascii=False,separators=(',',':')))
 oldjs=PREP_JS if 'sections' in c else ROUTE_JS
 script.set('src','/'+oldjs.replace('.js','-zh-hans.js')+'?v=1')
 d.set('lang',TAG)
 nav=one(d.xpath("//*[@id='ocf-staging-language']"));nav.set('aria-label','语言')
 summary=one(nav.xpath('./details/summary'));summary.text='简中';summary.set('aria-label','语言')
 one(nav.xpath('.//label/span')).text='语言'
 sel=one(nav.xpath('.//select'));one(sel.xpath("./option[@value='auto']")).text='浏览器语言'
 etree.SubElement(sel,'option',value=TAG,lang=TAG).text=NAMES[TAG]
 one(nav.xpath('.//button')).text='应用'
 links=one(nav.xpath('.//noscript'))
 for n in list(links):links.remove(n)
 for t,target in c['targets'].items():etree.SubElement(links,'a',href=target,lang=t).text=NAMES[t]
 for panel in d.xpath('//*[@data-staging-share-path]'):panel.set('data-staging-share-path',c['targets'][TAG])
 body=html.tostring(d,encoding='utf-8',doctype='<!doctype html>')+b'\n'
 verify(parse(body),TAG,c['targets'])
 return body
def dig(x):return sha256(x).hexdigest()
def build(stage,localized,out):
 paths=[p.relative_to(stage) for p in sorted(stage.rglob('index.html')) if p.relative_to(stage).parts[0] not in {'es','pt-br','fr','experiments'}]
 assert len(paths)==89 and {p.as_posix() for p in paths}=={p.relative_to(localized).as_posix() for p in localized.rglob('index.html')}
 shutil.copytree(stage,out);shutil.copytree(localized,out/PREFIX)
 receipt={'scope':'private five-locale route proof, not production admission','routes':{}}
 for p in paths:
  suffix=p.as_posix().removesuffix('index.html');e={}
  for tag,prefix in BASES.items():
   rel=Path(prefix)/p;raw=(stage/rel).read_bytes()
   result,c=old_route(raw,tag,suffix);(out/rel).write_bytes(result)
   assert (stage/rel).read_bytes()==raw
   e[tag]={'before':dig(raw),'after':dig(result)}
  body=new_route((localized/p).read_bytes(),(stage/p).read_bytes(),suffix);(out/PREFIX/p).write_bytes(body)
  e[TAG]={'after':dig(body)};receipt['routes'][suffix]=e
 for name in [ROUTE_JS,PREP_JS]:
  source=(stage/name).read_text()
  needle="const base = tag.toLowerCase().split('-')[0];"
  assert source.count(needle)==1
  new=source.replace(needle,needle+"\n      // Chinese Simplified only: explicit Traditional script/regions do not auto-switch.\n      if (base === 'zh' && !/^zh(?:-Hans(?:-|$)|-(?:CN|SG)(?:-|$)|$)/i.test(tag)) continue;")
  (out/name.replace('.js','-zh-hans.js')).write_text(new)
 receipt['existing_route_controls']=356
 receipt['new_routes']=89
 (out.parent/'routing-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print('89 five-locale route pairs; 356 existing pages restricted to exact route-control changes.')
if __name__=='__main__':build(*(Path(x).resolve() for x in sys.argv[1:]))
