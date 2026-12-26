"""Private four-language routing rehearsal on the exact staged text artifact.

Only French counterparts are added to existing verified route controls,
without otherwise altering any preexisting English/Spanish/PT page bytes.
The production input is a separate, fully verified post-installer artifact.
"""
import argparse
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
import re
import shutil

from lxml import etree, html

MOUNT = os.environ.get("OCF_TEST_SITE_MOUNT", "/ocf-website-staging/")
if MOUNT not in {"/", "/ocf-website-staging/"}:
    raise ValueError("Unsupported private rehearsal mount")
ATTR=re.compile(rb'\bdata-locale-config=(["\'])(?P<value>.*?)\1')
FR="fr"


def one(items):
    if len(items)!=1:
        raise ValueError(f"Expected one verified route control; got {len(items)}")
    return items[0]


def doc(data):
    return html.document_fromstring(data,parser=html.HTMLParser(encoding="utf-8"))


def config_of(page):
    return json.loads(one(page.xpath("//head/script[@data-locale-config]")).get("data-locale-config"))


def verify(page,locale,expected,fr=False):
    config=config_of(page)
    if config["current"]!=locale or config["fallback"]!="en-US" or config["targets"]!=expected or set(config["locales"])!=set(expected):
        raise ValueError(f"Unexpected route identity for {locale}: {config}")
    if fr and config["locales"][FR]!={"home":MOUNT+"fr/","browserBases":["fr"]}:
        raise ValueError("French regional fallback not exact")
    if config["locales"]["pt-BR"]!={"home":MOUNT+"pt-br/","browserBases":[]}:
        raise ValueError("Existing Portuguese fallback changed")
    nav=one(page.xpath("//*[@id='ocf-staging-language']"))
    options=[n.get("value") for n in nav.xpath(".//select/option")]
    links={n.get("lang"):n.get("href") for n in nav.xpath(".//noscript/a")}
    if options!=["auto",*expected] or links!=expected:
        raise ValueError("Picker and no-JS route targets differ")
    return config


def add_existing(original,locale,expected):
    config=verify(doc(original),locale,expected)
    old_attr=one(list(ATTR.finditer(original)))
    new_targets={**expected,FR:expected["en-US"].replace(MOUNT,MOUNT+"fr/",1)}
    config["targets"]=new_targets
    config["locales"][FR]={"home":MOUNT+"fr/","browserBases":["fr"]}
    value=escape(json.dumps(config,ensure_ascii=False,separators=(",",":")),quote=True).encode()
    body=original[:old_attr.start("value")]+value+original[old_attr.end("value"):]
    select=one(list(re.finditer(rb'</select>(?=</label><button[^>]*>[^<]*</button></form><noscript>)',body)))
    option='<option value="fr" lang="fr">Français</option>'.encode()
    body=body[:select.start()]+option+body[select.start():]
    end=one(list(re.finditer(rb'<a\b(?=[^>]*\blang="pt-BR")(?=[^>]*\bhref="'+
                            re.escape(expected["pt-BR"].encode())+rb'")[^>]*>[^<]*</a>(?=</noscript>)',body)))
    link=f'<a href="{new_targets[FR]}" lang="fr">Français</a>'.encode()
    body=body[:end.end()]+link+body[end.end():]
    restored=body.replace(option,b"",1).replace(link,b"",1)
    new_attr=one(list(ATTR.finditer(restored)))
    if restored[:new_attr.start("value")]+old_attr["value"]+restored[new_attr.end("value"):]!=original:
        raise ValueError("Existing locale changed beyond exact route-picker controls")
    verify(doc(body),locale,new_targets,fr=True)
    return body,new_targets


def french_page(raw,expected):
    page=doc(raw)
    old={k:expected[k] for k in ("en-US","es","pt-BR")}
    config=verify(page,"en-US",old)
    config["current"]="fr";config["targets"]=expected
    config["locales"][FR]={"home":MOUNT+"fr/","browserBases":["fr"]}
    script=one(page.xpath("//head/script[@data-locale-config]"))
    script.set("data-locale-config",json.dumps(config,ensure_ascii=False,separators=(",",":")))
    page.set("lang","fr")
    nav=one(page.xpath("//*[@id='ocf-staging-language']"))
    nav.set("aria-label","Langue")
    summary=one(nav.xpath("./details/summary"));summary.text="FR";summary.set("aria-label","Langue")
    one(nav.xpath(".//label/span")).text="Langue"
    select=one(nav.xpath(".//select"))
    one(select.xpath("./option[@value='auto']")).text="Langue du navigateur"
    etree.SubElement(select,"option",value="fr",lang="fr").text="Français"
    one(nav.xpath(".//button")).text="Appliquer"
    links=one(nav.xpath(".//noscript"))
    for n in list(links):links.remove(n)
    names={"en-US":"English","es":"Español","pt-BR":"Português (Brasil)","fr":"Français"}
    for tag,target in expected.items():etree.SubElement(links,"a",href=target,lang=tag).text=names[tag]
    for panel in page.xpath("//*[@data-staging-share-path]"):
        panel.set("data-staging-share-path",expected["fr"])
    body=html.tostring(page,encoding="utf-8",doctype="<!doctype html>")+b"\n"
    verify(doc(body),"fr",expected,fr=True)
    return body


def digest(raw):return sha256(raw).hexdigest()


def build(stage,french,output):
    if output.exists():raise ValueError("Need a new private output")
    paths=[p.relative_to(stage) for p in sorted(stage.rglob("index.html"))
           if p.relative_to(stage).parts[0] not in {"es","pt-br","fr","experiments"}]
    if len(paths)!=89 or {p.as_posix() for p in paths}!={p.relative_to(french).as_posix() for p in french.rglob("index.html")}:
        raise ValueError("French route inventory is incomplete")
    # The partial source text rehearsal contains no recording downloads.
    shutil.copytree(stage,output,ignore=shutil.ignore_patterns(".git","tools"))
    shutil.copytree(french,output/"fr")
    result={"scope":"private four-language staging text artifact, not production admission","routes":{}}
    for path in paths:
        suffix=path.as_posix().removesuffix("index.html")
        expected={"en-US":MOUNT+suffix,"es":MOUNT+"es/"+suffix,"pt-BR":MOUNT+"pt-br/"+suffix}
        evidence={}
        for locale,prefix in (("en-US",""),("es","es"),("pt-BR","pt-br")):
            relative=Path(prefix)/path
            original=(stage/relative).read_bytes()
            body,targets=add_existing(original,locale,expected)
            (output/relative).write_bytes(body)
            if (stage/relative).read_bytes()!=original:raise ValueError("Baseline was modified")
            evidence[locale]={"before":digest(original),"after":digest(body)}
        fr=french_page((french/path).read_bytes(),targets)
        (output/"fr"/path).write_bytes(fr)
        evidence["fr"]={"after":digest(fr)}
        result["routes"][suffix]=evidence
    (output/"french-routing-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
    print("89 exact four-language route pairs; 267 existing pages changed only within the language controls.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("stage","french","output"):p.add_argument(name,type=Path)
    a=p.parse_args();build(a.stage.resolve(),a.french.resolve(),a.output.resolve())
