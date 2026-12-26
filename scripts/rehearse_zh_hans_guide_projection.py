"""Rehearse all Simplified Chinese guide pages without modifying the approved site artifact.

The source layout, hooks, ids, original recordings, download destinations, and
English text inputs remain untouched. This is a guide-only rehearsal; it does
not enable Simplified Chinese routing, publish Pages, or change the recording catalog.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit, urlunsplit

from lxml import html
import yaml

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "docs/localization/drafts/zh-Hans/staging-ui"
CARD = "//article[contains(concat(' ',normalize-space(@class),' '),' edition-card ')]"
BLOCK = "//section[contains(concat(' ',normalize-space(@class),' '),' command-block ')]"
CATEGORIES = {'automation': '自动化', 'body': '身体', 'body-and-health': '身体与健康', 'cognition': '认知', 'communication': '沟通', 'emergency': '紧急情况', 'emotion': '情绪', 'experimental': '实验性', 'exploration': '探索', 'foundation': '基础', 'interpersonal': '人际关系', 'lifestyle': '生活方式', 'performance': '表现', 'sensory': '感官', 'sleep': '睡眠', 'preparation-learning': '准备学习'}
SCOPE_LABELS = {
    "Learned capability / readiness": "capability",
    "Lasting baseline / retained effect": "baseline",
    "Individual invocation / application": "application",
    "Conditional response episode": "episode",
}
HOOKS = ("data-share-copy", "data-session-locale", "data-format-sources", "data-transcript-src",
         "data-recording-id", "data-release-tag", "data-edition-content", "data-preparation-mark")
PATTERNS = (
    (r"Edition (\d+\.\d+\.\d+)", r"版次 \1"),
    (r"Read transcript — edition ([^ ]+) \(en-US\)", r"阅读英语逐字稿 — 版次 \1"),
    (r"((?:en-US|English) · [^·]+ · )edition (.+)", r"\1版次 \2"),
    (r"Canonical OCF source at ([0-9a-f]{12})", r"标准 OCF 源版本 \1"),
    (r"locale resource at pinned commit ([0-9a-f]{12})", r"固定提交 \1 的原始英文语言资源"),
    (r"View source changes for (.+)", r"查看 \1 的源代码更改"),
    (r"Artwork for (.+)", r"\1 的封面"),
    (r"Copy suggested filename for (FLAC|MP3)", r"复制 \1 建议文件名"),
    (r"Report an issue with (.+), edition (.+) \(opens GitHub\)", r"报告 \1（版次 \2）的问题（打开 GitHub）"),
    (r"Download transcript text for (.+), edition (\S+), (\S+)", r"下载 \1（版次 \2，\3）的逐字稿文字"),
    (r"Download timed subtitles for (.+), edition (\S+), (\S+)", r"下载 \1（版次 \2，\3）的带时间戳字幕"),
    (r"Original release asset, (TXT|VTT) for (.+), edition (\S+), (\S+)", r"\2（版次 \3，\4）的原始发布 \1 文件"),
    (r"Timed transcript", "带时间戳的逐字稿"),
)


def normalize(value):
    return " ".join((value or "").split())


def read(path):
    return json.loads(path.read_bytes())


def only(doc, xpath):
    rows = doc.xpath(xpath)
    if len(rows) != 1:
        raise ValueError(f"Expected one {xpath}; got {len(rows)}")
    return rows[0]


def rows(core, locale):
    out = {}
    for path in (core / "locales" / locale).glob("OCF-*.yaml"):
        row = yaml.safe_load(path.read_bytes())
        ident = row["function_id"]
        if row["locale"] != locale or ident in out:
            raise ValueError(f"Invalid source row: {path}")
        out[ident] = row
    if len(out) != 59:
        raise ValueError("Simplified Chinese rehearsal must cover all 59 guide identities")
    return out


def command_rows(row):
    return {c["command_id"]: c for c in [row["activation"], *row.get("secondary_commands", [])]
            if c.get("spoken_cue") and c.get("control", {}).get("documentation", {}).get("visible", True)}


def project_pairs(left, right, acc):
    """Pair only explicit localized text fields, preserving structural IDs."""
    if isinstance(left, dict) and isinstance(right, dict):
        a, b = left.get("text"), right.get("text")
        if isinstance(a, str) and isinstance(b, str) and a.strip() and b.strip():
            acc[normalize(a)].add(normalize(b))
        for key in left.keys() & right.keys():
            project_pairs(left[key], right[key], acc)
    elif isinstance(left, list) and isinstance(right, list):
        if len(left) != len(right):
            return
        for a, b in zip(left, right):
            if isinstance(a, dict) and isinstance(b, dict):
                for key in ("command_id", "semantic_id", "function_id", "id"):
                    if key in a and a[key] != b.get(key):
                        raise ValueError(f"Localized structure changed: {key}")
            project_pairs(a, b, acc)


def generic_copy():
    pairs = {}
    for u in read(DRAFT / "zh-Hans-ui-source-units.json")["units"]:
        pairs.setdefault(normalize(u["source"]),u["translation"].strip())
    pairs.update({
      "Primary activation":"主要启动","Secondary command":"辅助指令",
      "Activation steps":"启动步骤","How to use this function":"如何使用此功能",
      "Use and duration":"使用方式与时长","Listen and download":"聆听与下载",
      "Function change history":"功能变更历史","Sources and versions":"来源与版本",
      "Help improve this guide":"帮助改进此指南","Aphantasia-friendly tip":"适合心盲症的提示",
      "Monroe Institute background and references":"门罗研究所背景与参考资料",
      "No activation steps are published for this command.":"此指令尚未发布启动步骤。",
      "No activation steps are specified. Do not infer a procedure from the cue name.":"未指定启动步骤。不要根据提示语名称自行推断步骤。",
      "If you believe you have an emergency or poisoning, call your local emergency number first.":"如果认为发生紧急情况或中毒，请先拨打当地紧急电话。",
      "Choose an edition. The written instructions are available whether or not you use audio.":"请选择录音版次。无论是否使用音频，书面说明均可用。",
      "Current guidance:":"当前引导：","Release downloads":"发布文件下载","Timed transcript":"带时间戳的逐字稿","Audio preferences":"音频偏好设置",
      "Choose an edition. The written instructions are available whether or not you use audio. Release downloads open the original files; some browsers may use the server filename, so rename it locally if needed. This page does not buffer audio.":"请选择录音版次。无论是否使用音频，书面说明均可用。发布文件下载打开原始文件；部分浏览器可能使用服务器文件名，如有需要请在本地重命名。本页不缓存音频。",
      "— Historical language-study suggestions; this specific exercise is an OCF adaptation.":"— 历史语言学习建议；此具体练习为 OCF 改编。",
      "— Historical pairing suggestion; not efficacy or safety validation.":"— 历史组合建议，并非有效性或安全性验证。",
      "— Reported core pairing; not clinical or safety validation.":"— 记载的核心组合，并非临床或安全性验证。",
      "— Historical test-context suggestion; this specific exercise is an OCF adaptation.":"— 历史测试情境建议；此具体练习为 OCF 改编。",
      "— Reported goal/time and grading context; not demonstrated outcomes.":"— 记载的目标、时间和评分情境；并非已证明的结果。",
      "— Reported Let Go context; the approved wording is an OCF adaptation.":"— 记载的放下情境；已批准措辞为 OCF 改编。",
      "— Historical request for symbolic reasoning, not a demonstrated result.":"— 历史上的符号推理请求，并非已证明的结果。",
      "— Historical Release context; follow the current function instructions.":"— 历史 Release 情境；请遵循当前功能说明。",
      "— Historical bedtime context; follow the current Sleep instructions.":"— 历史就寝情境；请遵循当前睡眠说明。",
      "— Historical conversation pairing; listening guidance is an OCF addition.":"— 历史对话组合；聆听引导为 OCF 新增内容。",
      ": Monroe Institute Digital Archives. Choose “1990-10-07 - Bob’s Talk.” Monroe recalls the exercise’s origins in Explorer sessions.":"：门罗研究所数字档案。选择“1990-10-07 - Bob’s Talk”。门罗回忆了该练习在 Explorer 练习中的起源。",
      ": Monroe Institute Digital Archives. An early example in the original audio and unedited transcript.":"：门罗研究所数字档案。原始音频和未经编辑的逐字稿中的早期示例。",
      "Follow the steps below.":"请遵循下方步骤。","Home":"首页","Optional:":"可选：","Travel:":"出行：","Healing intention:":"疗愈意念：","Feeling protected:":"安全感：",
      "REBAL practice tips by Allyn Evans":"Allyn Evans 的 REBAL 练习技巧",
      "Sitio de pruebas · Traducción provisional":"测试网站 · 暂定译文"})
    pairs.update({
"Barbara Bullard, Hemi-Sync Odyssey—Part II (Fall 1993), PDF p. 1":"Barbara Bullard，《Hemi-Sync Odyssey—Part II》（1993 年秋季），PDF 第 1 页",
"High Performance-Ten (HP-10), © 1987, PDF p. 4":"《High Performance-Ten》（HP-10），© 1987，PDF 第 4 页",
"Shirley Bliley, H-Plus Potpourri (Summer 1990), PDF p. 2":"Shirley Bliley，《H-Plus Potpourri》（1990 年夏季），PDF 第 2 页",
})
    pairs.update({k.title():v for k,v in CATEGORIES.items()})
    pairs.update({f"Example {n}:": f"示例 {n}：" for n in range(1,10)})
    pairs.update({f"Command scope: {k}": f"指令范围：{v}" for k,v in read(DRAFT/"zh-Hans-guide-technical.json")["persistence"].items()})
    return pairs


def phrase(value, pairs):
    if not value:
        return value
    key = normalize(value)
    translated = pairs.get(key)
    if translated is None:
        for pattern, replace in PATTERNS:
            match = re.fullmatch(pattern, key)
            if match:
                translated = match.expand(replace)
                break
    if translated is None:
        return value
    return value[:len(value)-len(value.lstrip())] + translated + value[len(value.rstrip()):]


def replace_inline(node, translated, pairs):
    remaining = translated
    previous = None
    for child in node:
        text = normalize(child.text_content())
        if not text:
            raise ValueError("Cannot localize empty inline source element")
        localized = phrase(text, pairs)
        before, found, after = remaining.partition(localized)
        if not found:
            raise ValueError(f"Cannot preserve inline identity: {text!r}")
        if localized != text:
            if len(child):
                raise ValueError("Nested inline text needs a structural localization rule")
            child.text = localized
        if previous is None:
            node.text = before
        else:
            previous.tail = before
        previous = child
        remaining = after
    if previous is None:
        node.text = remaining
    else:
        previous.tail = remaining


def guide(source, en, fr, titles, technical, pairs):
    doc = html.document_fromstring(source, parser=html.HTMLParser(encoding="utf-8"))
    contracts = {name: len(doc.xpath(f"//*[@{name}]")) for name in HOOKS}
    immutable = tuple(doc.xpath(q) for q in (
        "//a/@href", "//script/@src", "//audio/@src", "//audio/@data-session-locale",
        "//audio/@data-format-sources", "//source/@src", "//track/@src",
        "//*[@data-transcript-src]/@data-transcript-src", "//main//code/text()"))
    root_id = en["function_id"]
    title = fr["title"]["text"]
    if normalize(only(doc, "//h1").text_content()) != normalize(en["title"]["text"]):
        raise ValueError(f"{root_id}: English guide title changed")
    if normalize(only(doc, "//*[@id='overview']").text_content()) != normalize(en["description"]["text"]):
        raise ValueError(f"{root_id}: English guide description changed")
    projected = defaultdict(set)
    project_pairs(en, fr, projected)
    local = {**pairs, **{k: next(iter(v)) for k, v in projected.items() if len(v) == 1},
             **titles}
    # Reconcile the handful of pinned website-specific editorial renderings
    # that differ from the raw canonical Core wording (not different commands).
    if root_id == "OCF-EXP-007":
        for command in command_rows(en).values():
            ident = command["command_id"]
            before = command["usage"]["text"]
            after = command_rows(fr)[ident]["usage"]["text"]
            local[normalize("Deliberately " + before[0].lower() + before[1:])] = (
                "有意识地" + after)
    if root_id == "OCF-EXP-002":
        command = command_rows(fr)["OCF-CMD-EXP-002-RELEASE"]
        cancel = command_rows(fr)["OCF-CMD-EXP-002-CANCEL"]["spoken_cue"]["text"]
        src = command["usage"]["text"]
        local["Places Insulate on hold; Plus Cancel ends the current adjustment."] = (
            src.replace("启动取消调整", cancel))
    # Apply whole paragraphs first so links/strong elements retain their identities.
    for node in doc.xpath("//main//*[self::p or self::li or self::summary or self::h3]"):
        text = normalize(node.text_content())
        new = local.get(text)
        if new and new != text:
            if node.xpath("ancestor::article[contains(concat(' ',normalize-space(@class),' '),' edition-card ')]"):
                continue
            replace_inline(node, new, local)
    only(doc, "//title").text = title + " — OCF"
    only(doc, "//h1").text = title
    only(doc, "//*[@id='overview']").text = fr["description"]["text"]
    for n in doc.xpath("//nav[contains(@class,'breadcrumbs')]/span"):
        n.text = title
    old_commands, new_commands = command_rows(en), command_rows(fr)
    if old_commands.keys() != new_commands.keys():
        raise ValueError(f"{root_id}: command identity changed")
    source_by_cue = {normalize(row["spoken_cue"]["text"]).casefold(): ident for ident, row in old_commands.items()}
    matched = set()
    # Whole paragraph localization may already have changed a unique cue; resolve
    # only from the frozen English cue or its matching localized command.
    local_by_cue = {normalize(row["spoken_cue"]["text"]).casefold(): ident for ident, row in new_commands.items()}
    for block in doc.xpath(BLOCK):
        cue = only(block, "./p[@class='spoken-cue']/strong")
        key = normalize(cue.text_content()).casefold()
        ident = source_by_cue.get(key) or local_by_cue.get(key)
        if ident is None or ident in matched:
            raise ValueError(f"{root_id}: unmatched or duplicate spoken cue")
        matched.add(ident)
        c = new_commands[ident]
        cue.text = c["spoken_cue"]["text"]
        old_steps = old_commands[ident].get("procedure_steps", [])
        new_steps = c.get("procedure_steps", [])
        def distinct(steps):
            values = []
            for step in steps:
                value = (step["operation"], step["instruction"]["text"])
                if not values or values[-1] != value:
                    values.append(value)
            return values
        left, right = distinct(old_steps), distinct(new_steps)
        visible = block.xpath("./ol/li")
        if visible:
            if len(left) != len(right) or len(visible) != len(left):
                raise ValueError(f"{root_id}/{ident}: procedure step inventory changed")
            for n, (a_op, a), (b_op, b) in zip(visible, left, right):
                if a_op != b_op or normalize(n.text_content()) not in (normalize(a), normalize(b)):
                    raise ValueError(f"{root_id}/{ident}: procedure order changed")
                n.text = b
    # Access Close is an explicit catalog-only role, not an ordinary public
    # function-guide activation. Preserve the exact existing omission.
    expected = set(old_commands)
    if root_id == "OCF-FND-001":
        catalog_only = "OCF-CMD-FND-001-ACCESS-CLOSE"
        if old_commands[catalog_only]["control"]["designation"] != "special":
            raise ValueError("Access Close is no longer a catalog-only special command")
        expected.remove(catalog_only)
    if matched != expected:
        raise ValueError(f"{root_id}: guide does not expose the exact command inventory")
    life = fr["lifecycle"]
    for node in doc.xpath("//main//p[starts-with(normalize-space(.),'Declared trigger conditions:')]"):
        if not life.get("trigger_conditions"):
            raise ValueError(f"{root_id}: missing locale trigger conditions")
        node.text = "已声明的触发条件：" + "；".join(life["trigger_conditions"])
    for node in doc.xpath("//main//p[@class='eyebrow']"):
        text = normalize(node.text_content())
        if text.startswith(root_id + " · "):
            categories = text.split(" · ")[1:]
            if any(c not in CATEGORIES for c in categories):
                raise ValueError(f"{root_id}: unexpected public category")
            node.text = root_id + " · " + " · ".join(CATEGORIES[c] for c in categories)
    behavior = only(doc, "//*[@id='behavior']/parent::*")
    only(behavior, ".//div[@class='technical-popover']/p").text = technical["template"].format(
        activation=technical["activation"][life["activation"]],
        persistence=technical["persistence"][life["persistence"]])
    scopes = life.get("scopes") or {}
    seen = set()
    for element in behavior.xpath("./following-sibling::ul[1]/li[strong]"):
        strong = only(element, "./strong")
        ident = SCOPE_LABELS.get(normalize(strong.text))
        if ident is None:
            continue
        if ident in seen or ident not in scopes:
            raise ValueError(f"{root_id}: lifecycle scope identity changed")
        seen.add(ident)
        scope = scopes[ident]
        text = fr.get("metadata_entries", {}).get(scope.get("description_key"), {}).get("text")
        text = text or technical["unprojected_scope_text"].get(root_id, {}).get(ident)
        if not text:
            raise ValueError(f"{root_id}: missing Simplified Chinese scope description")
        strong.text = technical["label"][ident]
        strong.tail = f" — {technical['persistence'][scope['persistence']]}：{text}"
    if seen != set(scopes):
        raise ValueError(f"{root_id}: lifecycle scope inventory changed")
    for card in doc.xpath(CARD):
        audio = only(card, "./audio[@data-session-locale]")
        for h3 in card.xpath("./div[@class='edition-heading']//h3"):
            h3.set("lang", audio.get("data-session-locale"))
        for transcript in card.xpath(".//*[@data-transcript-src]"):
            transcript.set("data-transcript-language", audio.get("data-session-locale"))
        for spec in card.xpath(".//*[contains(concat(' ',normalize-space(@class),' '),' download-specification ')]"):
            if spec.text:
                spec.text = re.sub(r"\b(\d+) channels\b", r"\1 个声道", spec.text)
    for anchor in doc.xpath("//details[@class='function-history']//a"):
        # Commit subjects are recorded source history, not localized summaries.
        anchor.set("lang", "en-US") if anchor.get("href", "").find("/commit/") >= 0 else None
    # Do not change recording headings, timestamps, hashes, filenames or source
    # data attributes. Only UI text and accessible labels receive translations.
    for node in doc.iter():
        if not isinstance(node.tag, str):
            continue
        if node.tag not in {"script", "style", "code", "time", "pre"} and not node.get("lang", "").startswith("en"):
            node.text = phrase(node.text, local)
        node.tail = phrase(node.tail, local)
        for attr in ("aria-label", "alt", "label", "placeholder", "title"):
            if attr in node.attrib:
                node.set(attr, phrase(node.get(attr), local))
    doc.set("lang", "zh-Hans")
    if {name: len(doc.xpath(f"//*[@{name}]")) for name in HOOKS} != contracts:
        raise ValueError(f"{root_id}: source layout hooks changed")
    after = tuple(doc.xpath(q) for q in (
        "//a/@href", "//script/@src", "//audio/@src", "//audio/@data-session-locale",
        "//audio/@data-format-sources", "//source/@src", "//track/@src",
        "//*[@data-transcript-src]/@data-transcript-src", "//main//code/text()"))
    if after != immutable:
        raise ValueError(f"{root_id}: an original link, recording or file identity changed")
    return doc, len(matched), len(seen), len(doc.xpath(CARD))


def render(source, core, output):
    if output.exists() or output.is_relative_to(ROOT):
        raise ValueError("Use a new private directory outside the source checkout")
    en, fr = rows(core, "en-US"), rows(core, "zh-Hans")
    if en.keys() != fr.keys():
        raise ValueError("English and Simplified Chinese source identities differ")
    titles = {en[k]["title"]["text"]: fr[k]["title"]["text"] for k in en}
    tech = read(DRAFT / "zh-Hans-guide-technical.json")
    pairs = generic_copy()
    paths = sorted(source.glob("functions/OCF-*/index.html"))
    if {p.parent.name for p in paths} != set(en):
        raise ValueError("English source guide HTML inventory differs")
    counts = Counter()
    files = {}
    for path in paths:
        ident = path.parent.name
        raw = path.read_bytes()
        doc, commands, scopes, recordings = guide(raw, en[ident], fr[ident], titles, tech, pairs)
        dest = output / "functions" / ident / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        localized = html.tostring(doc, encoding="utf-8", doctype="<!doctype html>", method="html") + b"\n"
        dest.write_bytes(localized)
        if path.read_bytes() != raw:
            raise ValueError("Source guide modified")
        counts.update(guides=1, commands=commands, scopes=scopes, recording_cards=recordings)
        files[ident] = {"english_sha256": sha256(raw).hexdigest(), "zh_hans_sha256": sha256(localized).hexdigest()}
    if counts["guides"] != 59 or counts["commands"] != 73 or counts["scopes"] != 73:
        raise ValueError(f"Guide inventory changed: {counts}")
    result = {"scope": "guide-only private rehearsal, not a locale admission", "counts": dict(counts), "files": files}
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("core", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    render(a.source.resolve(), a.core.resolve(), a.output.resolve())
