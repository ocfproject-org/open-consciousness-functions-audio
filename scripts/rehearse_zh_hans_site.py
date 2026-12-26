"""Compose a private five-language staging rehearsal without deploying Pages.

Simplified Chinese clones the existing layout and public metadata. This first route
composition is deliberately separate from the production exact-tree
admission and must pass full text/runtime and browser parity before promotion.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit

from lxml import etree, html
from build_public_site import render_markdown, _recommended_settings, _device_links
from preview_es_learn import DATA, load_projection
from rehearse_zh_hans_guide_projection import (
    ROOT, CATEGORIES, rows, command_rows, normalize, generic_copy,
    project_pairs, phrase, replace_inline, only,
)

DRAFT = ROOT / "docs/localization/drafts/zh-Hans"
UI = DRAFT / "staging-ui"
MOUNT = os.environ.get("OCF_TEST_SITE_MOUNT", "/ocf-website-staging/")
if MOUNT not in {"/", "/ocf-website-staging/"}:
    raise ValueError("Unsupported private rehearsal mount")
FR = MOUNT + "zh-hans/"


def parse(raw):
    return html.document_fromstring(raw, parser=html.HTMLParser(encoding="utf-8"))


def article(doc):
    return only(doc, "//main//article[contains(concat(' ',normalize-space(@class),' '),' docs-content ')]")


def fragment(markup):
    return html.fragment_fromstring("<div>" + markup + "</div>")


def read(path):
    return json.loads(path.read_bytes())


def merge_prose(en, fr, acc):
    """Map source DOM units without changing the source links or structure."""
    a, b = fragment(render_markdown(en)), fragment(render_markdown(fr))
    for tag in ("h1", "h2", "h3", "h4", "p", "li", "a", "strong", "em", "summary"):
        left, right = a.xpath(".//" + tag), b.xpath(".//" + tag)
        if len(left) != len(right):
            continue
        for x, y in zip(left, right):
            v, w = normalize(x.text_content()), normalize(y.text_content())
            if v and w:
                acc[v].add(w)
            if [c.tag for c in x] == [c.tag for c in y]:
                for x1, y1 in [(x,y), *zip(x,y)]:
                    for old, new in ((x1.text,y1.text),(x1.tail,y1.tail)):
                        old,new=normalize(old),normalize(new)
                        if old and new:
                            acc[old].add(new)


def create_pairs(core_listening, en, fr):
    generic = generic_copy()
    for name in ("zh-Hans-chain-ui.tsv", "morning-routine-zh-Hans-display.tsv"):
        for line in (UI/name).read_text(encoding="utf-8").splitlines():
            a,b=line.split("\t",1)
            generic.setdefault(normalize(a),b.strip())
    for unit in read(UI/"zh-Hans-live-route-ui-worklist.json")["units"]:
        generic.setdefault(normalize(unit["source"]),unit["translation"])
    for filename in ("shell-messages.json","stereo-check-messages.json","theme-preferences-messages.json",
                     "contribution-messages.json","playback-catalog-messages.json"):
        for entry in read(DRAFT/filename).get("messages",{}).values():
            if isinstance(entry,list) and len(entry)==2:
                generic.setdefault(normalize(entry[0]),entry[1])
    more=defaultdict(set)
    for name in ("start-here","get-involved","privacy","how-it-works","smart-play","glossary","function-chains",
                 "listening/android","listening/ios","listening/linux","listening/macos","listening/windows"):
        a=(ROOT/"docs/website"/(name+".md")).read_text(encoding="utf-8")
        b=(DRAFT/(name+".md")).read_text(encoding="utf-8")
        merge_prose(a,b,more)
    merge_prose(core_listening.read_text(encoding="utf-8"),
                (DRAFT/"listening-guide.md").read_text(encoding="utf-8"),more)
    merge_prose(_recommended_settings("22e65458a575e0a876a46f5d76b779521f758dc4")+_device_links(),
                (DRAFT/"listening-device-help.md").read_text(encoding="utf-8"),more)
    for fid in en:
        project_pairs(en[fid],fr[fid],more)
    generic.update({k: next(iter(v)) for k,v in more.items() if len(v)==1})
    generic.update({
        "Open Consciousness Functions":"Open Consciousness Functions",
        "Guided audio for focus,":"用于专注、",
        "relaxation and rest.":"放松及休息的引导音频。",
        "Take":"以","as an example. Once you’ve learned it,":"为例，学会以后，",
        "works like a human hotkey. Use it as taught and give yourself a moment to settle. You don’t have to replay the recording or repeat the guided exercise.":"就像人的快捷键。按照已学方式使用它，让自己有一点时间安定下来。不必再次播放录音或重复引导练习。",
        "59 FUNCTION GUIDES ·":"59 项功能指南 ·",
        "PUBLISHED SESSIONS":"已发布练习",
        "Find a guide, then choose how to listen":"查找指南，再选择聆听方式",
        "Search all 59 function guides by title, current cue, category, or purpose. Each recording retains its original release files.":"按标题、当前提示语、类别或目的搜索全部 59 项功能指南。每份录音保留原始发布文件。",
        "Published editions and all function guides":"已发布录音版次和全部功能指南",
        "Find a practice":"查找练习","178 recordings":"178 份录音",
        "Published audio":"已发布音频","Published recording available":"有原始英文录音可用",
        "Function guide · no recording in the current release":"功能指南 · 当前发布版本没有录音",
        "Function guides remain available independently of audio.":"无论音频是否可用，功能指南均可使用。",
        "Search title, ID, description, current cue, category, or use":"搜索标题、ID、描述、当前提示语、类别或用途",
        "Search functions, cues, categories, or uses":"搜索功能、提示语、类别或用途",
        "Search by practice and category. Open a function guide to read, listen, or download its original edition.":"按练习及类别搜索。打开功能指南即可阅读、聆听或下载其原始录音版次。",
        "All releases":"所有发布版本","Read instructions":"阅读说明",
        "Published editions and direct download links are listed below.":"下方列有已发布的录音版次和直接下载链接。",
        "No functions match these filters.":"无功能符合这些筛选条件。",
        "Save download list":"保存下载列表","Save MP3 playlist":"保存 MP3 播放列表","Clear selected files":"清除已选文件",
        "Audio availability":"音频可用性","All documentation":"所有文档","With audio":"附有音频","Documentation only":"仅文档",
        "Individual session downloads":"单个练习下载",
        "Release notes":"发布说明","Read the published release notes":"阅读已发布的发布说明",
        "Adds Energy Ball to the audio library alongside the function guide.":"在功能指南之外，将能量球加入音频库。",
        "What changed in edition 0.3.0":"版次 0.3.0 变更内容",
        "What changed in edition 0.2.0":"版次 0.2.0 变更内容",
        "Paired source release:":"配套源发布版本：",
        "Publishes audio edition 0.2.0: all 58 canonical functions plus Preparation Learning, narrated by Mike — Original Voice in en-US.":"发布音频版次 0.2.0：全部 58 项标准功能及准备学习，由 Mike — Original Voice 以英语（en-US）旁白。",
        "Browse the 59 function guides":"浏览 59 项功能指南","Open Preparation Learning":"打开准备学习",
        "Voice":"声音","Audio unavailable":"音频不可用","From":"来自",
        "Current cues, function descriptions, and audio availability":"当前提示语、功能描述和音频可用性",
        "Check your audio, then learn the preparation":"检查音频，再学习准备练习",
        "Choose your next practice":"选择下一项练习",
        "Also available:":"另可查看：","sessions in your selected edition":"所选录音版次中的练习",
        "Join the OCF Community Discord":"加入 OCF Discord 社区",
        "feedback":"反馈","/ Preparation Learning":"/ 准备学习",
        ", coordination commit c79421aee896c49e7da8e52c9171aa5568274291.":"，协调提交 c79421aee896c49e7da8e52c9171aa5568274291。",
        "— Overlapping sports suggestions; today’s selection and order are OCF-authored.":"— 重叠的体育练习建议；当前的选择及顺序由 OCF 编写。",
        "— Partial learning overlap only; Information Access and today’s order are OCF additions.":"— 仅部分学习练习重叠；信息接入和当前顺序为 OCF 新增内容。",
        "Site de test · Traduction provisoire":"测试网站 · 暂定译文",
    })
    generic.update(read(DRAFT/"learn-labels.json")["labels"])
    generic.update({
      "· Current public project explanation; exact cues remain in the relevant function guide":"· 当前公开项目说明；准确提示语仍以相关功能指南为准",
      "· pp. 69–71; explicit contrast on p. 70":"· 第 69–71 页；第 70 页明确作出对比",
      "explains the terms used in a session.":"解释练习中的术语。",
      "in the":"在",
      "Inspired by the Human Plus approach developed by Robert Monroe, OCF seeks to build on these ideas through an open, community-driven project that anyone can explore.":"OCF 受到 Human Plus 方法（由罗伯特·门罗开发）的启发，希望通过一个任何人都可探索的开放式社区项目进一步发展这些思想。",
      "How OCF works explains the guidance, learned cues and stereo sound. Get involved to suggest a change, help translate or share feedback.":"OCF 如何运作说明引导、已学提示语及立体声。参与贡献可提出更改建议、帮助翻译或分享反馈。",
      "Get involved":"参与贡献",
    })
    generic.update({en[k]["title"]["text"]:fr[k]["title"]["text"] for k in en})
    for group in ("Learning","Performance","Communication","Emotional reset","Decision","Morning","Work",
                  "Recovery","Sleep preparation","Dreams","Problem-solving","Habits","Action","Physical maintenance",
                  "Daily learning","Evening problem-solving","Weight management"):
        generic["Learn or use each step in "+group]="学习或使用"+generic.get(group,group)+"的每个步骤"
    for key,label in CATEGORIES.items():
        generic[key.title()]=label
    return generic


def translate_dom(doc,pairs,unresolved):
    for n in doc.xpath("//main//*[self::p or self::li or self::summary or self::h1 or self::h2 or self::h3 or self::h4 or self::a or self::label]"):
        if n.xpath("ancestor::article[contains(concat(' ',normalize-space(@class),' '),' edition-card ')]"):
            continue
        text=normalize(n.text_content());target=pairs.get(text)
        if any(c.tag in ('input','select','br') for c in n):continue
        if text.startswith("Inspired by the Human Plus approach developed by Robert Monroe,"):
            links=n.xpath("./a")
            assert len(links)==2
            n.text="OCF 受到 ";links[0].text="Human Plus";links[0].tail=" 方法（由"
            links[1].text="罗伯特·门罗";links[1].tail="开发）的启发，希望通过一个任何人都可探索的开放式社区项目进一步发展这些思想。"
            continue
        if text.startswith("How OCF works explains the guidance, learned cues"):
            links=n.xpath("./a");assert len(links)==2
            n.text="";links[0].text="OCF 如何运作";links[0].tail="说明引导、已学提示语及立体声。"
            links[1].text="参与贡献";links[1].tail="可提出更改建议、帮助翻译或分享反馈。"
            continue
        if target and target!=text:
            try:replace_inline(n,target,pairs)
            except ValueError:unresolved[text]+=1
    for n in doc.iter():
        if not isinstance(n.tag,str):
            continue
        if n.tag not in ("script","style","code","pre","time") and not n.get("lang","").startswith("en"):
            n.text=phrase(n.text,pairs)
        n.tail=phrase(n.tail,pairs)
        for attr in ("aria-label","placeholder","title","alt","data-label"):
            if attr in n.attrib:
                n.set(attr,phrase(n.get(attr),pairs))


def rewrite_article(doc,markup,keep_ids=True):
    target=article(doc)
    new=fragment(markup)
    if keep_ids:
        oldh=target.xpath(".//*[self::h1 or self::h2 or self::h3 or self::h4]")
        newh=new.xpath(".//*[self::h1 or self::h2 or self::h3 or self::h4]")
        if [x.tag for x in oldh]!=[x.tag for x in newh]:
            raise ValueError("Editorial heading inventory changed")
        for a,b in zip(oldh,newh):
            if a.get("id"):
                b.set("id",a.get("id"))
    for c in list(target):target.remove(c)
    target.text=new.text
    for c in list(new):target.append(c)


def make_index(stage,en,fr):
    original=read(stage/"documentation-index.json")
    by={}
    for r in original["functions"]:
        fid=r["function_id"];source=en[fid];translated=fr[fid]
        if r["title"]!=source["title"]["text"] or r["description"]!=source["description"]["text"]:
            raise ValueError("Canonical guide index changed: "+fid)
        r["title"]=translated["title"]["text"];r["description"]=translated["description"]["text"]
        r["primary_category_label"]=CATEGORIES[r["primary_category"]]
        r["cues"]=[row["spoken_cue"]["text"] for i,row in command_rows(translated).items()
                   if i!="OCF-CMD-FND-001-ACCESS-CLOSE"]
        r["search_terms"]=[r["title"],r["description"],*r["cues"],
                          *[x["text"] for x in translated.get("common_uses",[]) if x.get("semantic_id")]]
        by[fid]=r
    if len(by)!=59:raise ValueError("Guide index incomplete")
    return original,by


def project_browse(doc,by):
    cards=doc.xpath("//*[@data-function-card]")
    if len(cards)!=59:raise ValueError("Browse card inventory changed")
    for card in cards:
        fid=card.get("data-learned-id");r=by[fid]
        only(card,"./h2/a").text=r["title"]
        paragraphs=card.xpath("./p")
        paragraphs[0].text=r["primary_category_label"]+" · "+fid
        paragraphs[1].text=r["description"]
        card.set("data-search"," ".join([fid,r["title"],r["description"],*r["cues"],*r["search_terms"],card.get("data-search","")]).casefold())
    for opt in doc.xpath("//*[@id='category-filter']/option[@value]"):
        if opt.get("value") in CATEGORIES:opt.text=CATEGORIES[opt.get("value")]
    for group in doc.xpath("//*[@data-domain-group]"):
        cat=group.get("data-domain-group")
        if cat in CATEGORIES:only(group,"./h2").text=CATEGORIES[cat]


def project_downloads(doc,by):
    cards=doc.xpath("//*[@data-download-card]")
    if len(cards)!=178:raise ValueError("Download card inventory changed")
    for card in cards:
        fid=card.get("data-function-id")
        title="准备学习" if fid=="preparation-learning" else by[fid]["title"]
        only(card,"./header/h2/a").text=title
        old=card.get("data-download-search","")
        cues=[] if fid=="preparation-learning" else by[fid]["cues"]
        card.set("data-download-title",title)
        card.set("data-download-search"," ".join([title,*cues,old]).casefold())
        if cues:
            node=only(card,"./header/p[@class='download-cues']")
            node.text="中文指南提示语："+" · ".join(cues)
            prior=json.loads(card.get("data-download-cues","[]"))
            card.set("data-download-cues",json.dumps([*cues,*prior],ensure_ascii=False))
        for a in card.xpath(".//a[@download]"):
            fmt=a.getparent().get("data-format-content","").upper()
            if fmt:
                a.text="下载 "+fmt
                a.set("aria-label",f"下载 {title} 的英文 {fmt}，版次 {card.get('data-edition')}")
        for spec in card.xpath(".//*[@class='download-file-specification']"):
            if spec.text:spec.text=spec.text.replace(" channels"," 个声道")


def reference(doc,by):
    records=doc.xpath("//*[@data-reference-row]")
    if len(records)!=59:raise ValueError("Quick Reference inventory changed")
    for r in records:
        fid=r.get("data-learned-id");row=by[fid]
        only(r,"./th/a").text=row["title"]
        for n in r.xpath("./th/*[@class='category-chip']"):n.text=row["primary_category_label"]
        cells=r.xpath("./td")
        cues=cells[0].xpath(".//strong")
        if len(cues)!=len(row["cues"]):raise ValueError("Quick Reference cue count changed: "+fid)
        for n,c in zip(cues,row["cues"]):n.text=c
        cells[1].text=row["description"]
        r.set("data-search"," ".join([fid,row["title"],*row["cues"],row["description"],r.get("data-search","")]).casefold())


def localized_sections(markdown, identifiers):
    wrapper=fragment(render_markdown(markdown))
    heads=[n for n in wrapper if n.tag in ("h1","h2","h3","h4")]
    if len(heads)!=len(identifiers):
        raise ValueError("Simplified Chinese section inventory changed")
    result={}
    current=None
    counter=iter(identifiers)
    for n in list(wrapper):
        if n.tag in ("h1","h2","h3","h4"):
            current=next(counter)
            n.set("id",current)
            result[current]=[]
        if current is None:
            raise ValueError("Unexpected content before heading")
        result[current].append(n)
    return result


def listening(doc):
    target=article(doc)
    ids=["listening-guide","preparation-learning-first","project-overview","before-listening",
         "choosing-a-function","commands-and-cues","headphones-and-stereo","volume","repeated-listening",
         "practice-between-sessions","ongoing-functions","manual-functions","sleep-and-wakefulness",
         "transcripts","players-and-playback-settings","editions-and-versions","accessibility",
         "imagery-is-not-required","precautions","feedback","after-the-session","common-questions",
         "does-every-function-have-a-recording","should-i-say-a-cue-by-itself",
         "do-i-need-to-notice-a-particular-sensation","are-stereo-headphones-required-for-binaural-channel-separated-audio",
         "which-transcript-should-i-read","function-guides"]
    body=localized_sections((DRAFT/"listening-guide.md").read_text(encoding="utf-8"),ids)
    smart_ids=["smart-play","common-questions","how-do-i-move-my-settings-to-another-browser",
               "why-don-t-i-see-smart-play-settings-or-all-the-choices","does-smart-play-change-the-files-i-download",
               "what-if-a-smart-play-selection-doesn-t-play"]
    smart=localized_sections((DRAFT/"smart-play.md").read_text(encoding="utf-8"),smart_ids)
    device=localized_sections((DRAFT/"listening-device-help.md").read_text(encoding="utf-8"),
                              ["recommended-audio-settings","processing-preferences","device-specific-setup"])
    stereo=deepcopy(only(target,".//*[@id='stereo-test']"))
    glossary=deepcopy(only(target,".//*[@id='glossary-link']"))
    before={x.get("id") for x in target.xpath(".//*[@id]")}
    for child in list(target):target.remove(child)
    target.text=None
    def append(parts):
        for child in parts:target.append(child)
    target.append(etree.Element("span",id="welcome-to-ocf"))
    append(body["listening-guide"]);target.append(stereo);target.append(glossary)
    order=["project-overview","preparation-learning-first",*ids[3:]]
    for ident in order:
        if ident=="project-overview":target.append(etree.Element("span",id="what-ocf-is"))
        if ident=="before-listening":target.append(etree.Element("span",id="a-comfortable-environment"))
        if ident=="editions-and-versions":append(smart["smart-play"])
        if ident=="function-guides":
            for key in smart_ids[2:]:append(smart[key])
        append(body[ident])
    for ident in ("recommended-audio-settings","device-specific-setup"):
        section=etree.SubElement(target,"section",id=ident,attrib={"class":"guide-section"})
        for part in device[ident]:
            if part.tag=="h2":part.attrib.pop("id",None)
            section.append(part)
        if ident=="recommended-audio-settings":
            for part in device["processing-preferences"]:section.append(part)
    after={x.get("id") for x in target.xpath(".//*[@id]")}
    if not before<=after:
        raise ValueError("Listening anchor lost: "+str(sorted(before-after)))


def chain_cues(doc,en,fr):
    for node in doc.xpath("//main//*[@class='chain-spoken-cue']"):
        link=node.getprevious()
        if link is None or link.tag!="a":raise ValueError("Chain cue lost its guide link")
        match=re.search(r"OCF-[A-Z]+-\d{3}",link.get("href",""))
        if not match:raise ValueError("Chain cue guide identity missing")
        fid=match.group()
        old=normalize(node.text_content()).strip("()").casefold()
        a={normalize(x["spoken_cue"]["text"]).casefold():k for k,x in command_rows(en[fid]).items()}
        if old not in a:raise ValueError(f"Chain cue not in canonical source: {fid}/{old}")
        node.text="("+command_rows(fr[fid])[a[old]]["spoken_cue"]["text"]+")"
    for card in doc.xpath("//*[@data-chain-card]"):
        card.set("data-chain-search",card.get("data-chain-search","")+" "+normalize(card.text_content()))


def refresh_toc(doc):
    for anchor in doc.xpath("//a[starts-with(@href,'#') and not(ancestor::*[@id='ocf-staging-language'])]"):
        ident=unquote(anchor.get("href")[1:])
        if not ident:continue
        nodes=doc.xpath("//*[@id=$id]",id=ident)
        if len(nodes)!=1:continue
        heading=nodes[0]
        if heading.tag not in ("h1","h2","h3","h4"):
            candidates=heading.xpath("./h1|./h2|./h3|./h4")
            if candidates:heading=candidates[0]
        if heading.tag in ("h1","h2","h3","h4") and not len(anchor):
            if anchor.xpath("ancestor::nav|ancestor::aside|ancestor::details[contains(@class,'toc')]"):
                anchor.text=normalize(heading.text_content())


def source_route(path,relative):
    directory = "" if relative.parent == Path(".") else relative.parent.as_posix() + "/"
    return urljoin(MOUNT + directory, path)


def route_links(doc,relative,routes,jsfiles):
    for n in doc.iter():
        if not isinstance(n.tag,str):continue
        for attr in ("href","src","data-transcript-src","data-learned-src","data-search-src","data-source-src"):
            raw=n.get(attr)
            if not raw or raw.startswith(("#","//")) or urlsplit(raw).scheme:continue
            parsed=urlsplit(source_route(raw,relative))
            if not parsed.path.startswith(MOUNT):continue
            route=parsed.path[len(MOUNT):]
            # Original raw/timed audio text and files stay on their original routes.
            if route.startswith("zh-hans/"):
                n.set(attr,urlunsplit(("", "", parsed.path,parsed.query,parsed.fragment)));continue
            if attr=="src" and n.tag=="script":
                basename=Path(route).name
                if basename=="player.js" and "smart-play/" in route:basename="smart-player-zh-Hans.js"
                elif basename=="morning.js":basename="morning-zh-Hans.js"
                elif basename=="affirmations.js":basename="affirmations-zh-Hans.js"
                elif basename=="affirmations-data.js":basename="canonical-original-not-localized"
                if basename in jsfiles:
                    parsed=parsed._replace(path=FR+"assets/ui/"+basename,query="v=zh-hans-rehearsal-1")
            elif attr=="href" and n.tag=="a" and "download" not in n.attrib and not n.get("lang","").startswith("en"):
                key=route.strip("/")
                if key in routes:
                    parsed=parsed._replace(path=FR+(key+"/" if key else ""))
            elif attr=="data-search-src" and "documentation-index.json" in route:
                parsed=parsed._replace(path=FR+"documentation-index.json")
            n.set(attr,urlunsplit(("","",parsed.path,parsed.query,parsed.fragment)))


def build(stage,guides,runtime,practice,core,core_listening,output):
    if output.exists() or output.is_relative_to(ROOT):raise ValueError("Fresh private output required")
    en,fr=rows(core,"en-US"),rows(core,"zh-Hans")
    pairs=create_pairs(core_listening,en,fr)
    index,by=make_index(stage,en,fr)
    french=output/"zh-hans";french.mkdir(parents=True)
    js=french/"assets/ui";js.mkdir(parents=True)
    for base in (runtime,practice):
        for p in base.glob("*.js"):shutil.copyfile(p,js/p.name)
    (french/"documentation-index.json").write_text(json.dumps(index,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    for filename in ("browse-catalog.json","source.json","catalog.json"):
        shutil.copyfile(stage/filename,french/filename)
    shutil.copytree(guides/"transcriptions",french/"transcriptions")
    _,_,_,_,learn_render=load_projection(DATA,DRAFT,locale="zh-Hans");learn=learn_render()
    paths=[p for p in sorted(stage.rglob("index.html"))
           if p.relative_to(stage).parts[0] not in {"es","pt-br","fr","experiments"}]
    routes={p.relative_to(stage).parent.as_posix().strip(".") for p in paths}
    expected={*["functions/"+fid for fid in by],"","functions","downloads","quick-reference"}
    if not expected<=routes or len(routes)!=89:raise ValueError("English route inventory changed")
    static_docs={"how-it-works":"how-it-works","privacy":"privacy","native-apps":"native-apps",
                 **{"listening/"+p:"listening/"+p for p in ("android","ios","linux","macos","windows")}}
    residual=Counter();seen=[]
    for source in paths:
        rel=source.relative_to(stage);route=rel.parent.as_posix().strip(".")
        if route.startswith("functions/OCF-"):
            doc=parse((guides/rel).read_bytes())
        else:
            doc=parse(source.read_bytes())
            if route in learn:
                rewrite_article(doc,learn[route],keep_ids=False)
            elif route in static_docs:
                rewrite_article(doc,render_markdown((DRAFT/(static_docs[route]+".md")).read_text(encoding="utf-8")))
            elif route=="listening":
                listening(doc)
            else:
                if route=="functions":project_browse(doc,by)
                elif route=="downloads":project_downloads(doc,by)
                elif route=="quick-reference":reference(doc,by)
                elif route=="function-chains":chain_cues(doc,en,fr)
                elif route=="relationships":
                    for eyebrow in doc.xpath("//main//p[@class='eyebrow']"):
                        if normalize(eyebrow.text_content()).startswith("From OCF-"):
                            eyebrow.text=normalize(eyebrow.text_content()).replace("From ","来自 ",1)
                elif route=="preparation-learning":
                    body=article(doc)
                    box=etree.SubElement(body,"section",{"class":"guide-section","id":"guion-zh-hans"})
                    etree.SubElement(box,"h2").text="准备学习中文文字"
                    etree.SubElement(box,"p").text="可阅读或用自己的声音录制的暂定译文。原始录音及字幕仍为英文。"
                    etree.SubElement(box,"a",href=FR+"transcriptions/preparation-learning-zh-Hans.txt",download="preparation-learning-zh-Hans.txt").text="下载中文文字（TXT）"
                    details=etree.SubElement(box,"details");etree.SubElement(details,"summary").text="阅读完整文字"
                    for para in (guides/"transcriptions/preparation-learning-zh-Hans.txt").read_text(encoding="utf-8").split("\n\n"):
                        if para.strip():etree.SubElement(details,"p").text=para.strip()
        translate_dom(doc,pairs,residual)
        if route=="function-chains":
            for row in doc.xpath("//*[@data-chain-card]"):
                row.set("data-chain-search",row.get("data-chain-search","")+" "+normalize(row.text_content()))
        if route.startswith("learn"):
            for n in doc.xpath("//main//details[@class='learn-evidence']//li/a"):
                tail=n.tail or ""
                if " · " in tail:
                    tail=re.sub(r"\bpp?\. ([0-9–, ]+)",r"第 \1 页",tail)
                    tail=re.sub(r"\bWaves? ([IVX–, ]+)",r"第 \1 波",tail)
                    n.tail=tail
        if route=="preparation-learning":
            for n in doc.xpath("//main//*[contains(@class,'download-specification')]"):
                if n.text:n.text=re.sub(r"\b(\d+) channels\b",r"\1 个声道",n.text)
        refresh_toc(doc)
        doc.set("lang","zh-Hans")
        route_links(doc,rel,routes,{p.name for p in js.glob("*.js")})
        # Preserve the page's actual stable heading for route title.
        heading=doc.xpath("//main//h1")
        if heading:
            only(doc,"//title").text=normalize(heading[0].text_content())+" — OCF"
        dest=french/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(html.tostring(doc,encoding="utf-8",doctype="<!doctype html>")+b"\n")
        seen.append(route)
    result={"scope":"private Simplified Chinese 89-route composition; language admission and browser QA pending",
            "routes":seen,"unresolved_inline_candidates":dict(residual),"runtime_files":sorted(p.name for p in js.glob("*.js"))}
    (output/"receipt.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(f"Composed {len(seen)} Simplified Chinese routes; {len(residual)} inline candidates require review.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("stage","guides","runtime","practice","core","core_listening","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args();build(*(getattr(a,k).resolve() for k in ("stage","guides","runtime","practice","core","core_listening","output")))
