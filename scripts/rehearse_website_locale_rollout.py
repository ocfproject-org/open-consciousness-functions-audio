"""Assemble a review-only locale rollout on the official Pages layout.

Inputs are the verified English Pages artifact and an exact independently
tested staging tree. No switch of the production release gate or deployment
is performed. Keep the rollback artifact untouched.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from lxml import etree, html

STAGE = b"/ocf-website-staging/"
STAGE_ORIGIN = b"https://ocfproject-org.github.io"
OFFICIAL_ORIGIN = b"https://ocfproject.org"
SHARED = ("staging-language.js", "staging-theme.js", "staging-share.js", "staging.css")
TEXT = {".html", ".js", ".css", ".json", ".svg"}
HEAD = b"<!-- ocf-locale-rehearsal-head -->"
TAIL = b"<!-- /ocf-locale-rehearsal-head -->"
NAV = b"<!-- ocf-locale-rehearsal-nav -->"
END = b"<!-- /ocf-locale-rehearsal-nav -->"
RELEASE_INPUTS = (
    "catalog.json", "documentation-index.json", "source.json",
    "assets/data/smart-play/registry.json",
)
CSS = """
.site-header > #ocf-staging-language {
    display: block; flex: 0 0 auto; padding: 0; background: transparent;
    color: inherit; text-align: start; font-size: .875rem;
}
#ocf-staging-language details { position: relative; }
#ocf-staging-language summary {
    display: flex; align-items: center; justify-content: center; gap: .3rem;
    min-width: 48px; min-height: 44px; padding: 0 .4rem; cursor: pointer;
    border: 1px solid var(--line); border-radius: .25rem; list-style: none;
}
#ocf-staging-language summary::-webkit-details-marker { display: none; }
#ocf-staging-language summary::after { content: ""; width: .35em; height: .35em;
    border: solid currentColor; border-width: 0 1px 1px 0;
    transform: translateY(-.12em) rotate(45deg);
}
#ocf-staging-language summary:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }
#ocf-staging-language .ocf-language-panel {
    position: absolute; inset-inline-end: 0; inset-block-start: calc(100% + .4rem);
    z-index: 20; width: max-content; max-width: min(22rem, calc(100vw - 2rem));
    box-sizing: border-box; padding: .75rem; background: var(--paper);
    color: var(--ink); border: 1px solid var(--line); border-radius: .25rem;
    box-shadow: 0 .3rem .8rem #0004;
}
#ocf-staging-language .ocf-language-panel > span { display: block; margin-bottom: .4rem; color: var(--muted); }
#ocf-staging-language form[data-ocf-language-picker]:not([hidden]) {
    display: flex; align-items: end; flex-wrap: nowrap; margin: 0; gap: .5rem;
}
#ocf-staging-language form[data-ocf-language-picker] label {
    display: grid; min-width: 0; gap: .25rem; margin: 0;
}
#ocf-staging-language :is(select, button) { min-height: 44px; margin: 0; padding-inline: .5rem; font: inherit; }
#ocf-staging-language select { min-width: 0; max-width: 100%; width: auto; }
#ocf-staging-language noscript a { display: inline-flex; align-items: center; min-height: 44px;
    color: inherit; text-decoration: underline; margin-inline-end: .5rem; }
@media (max-width: 1080px) {
    .site-header:has(> #ocf-staging-language) {
        grid-template-columns: minmax(0, 1fr) auto auto auto; gap: 0 .5rem;
    }
    .site-header:has(> #ocf-staging-language) .brand { grid-column: 1; grid-row: 1; }
    .site-header:has(> #ocf-staging-language) .preferences-open {
        grid-column: 3; grid-row: 1; justify-self: end; min-width: 0;
    }
    .site-header:has(> #ocf-staging-language) .mobile-nav {
        display: contents;
    }
    .site-header:has(> #ocf-staging-language) .mobile-nav > summary {
        position: static; grid-column: 2; grid-row: 1; width: auto;
    }
    .site-header:has(> #ocf-staging-language) .mobile-nav > nav {
        grid-column: 1 / -1; grid-row: 2;
    }
    .site-header > #ocf-staging-language { grid-column: 4; grid-row: 1; }
}
@media (max-width: 380px) {
    .site-header:has(> #ocf-staging-language) .brand-mark { width: 34px; height: 34px; }
    .site-header:has(> #ocf-staging-language) .brand-short {
        position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%);
    }
    .site-header:has(> #ocf-staging-language) :is(.mobile-nav > summary, .preferences-open) {
        width: auto; padding-inline: .4rem;
    }
}
"""
PICKER_CSS = b'<link rel="stylesheet" href="/locale-switch-preview.css?v=3">'
STAGED_PICKER = re.compile(rb'<nav\b[^>]*\bid="ocf-staging-language"[^>]*>.*?</nav>', re.S)


def compact_picker(nav, locale):
    # Keep the original form, script bindings and no-script links in one disclosure.
    label = only_xpath(nav, "./form/label/span").text
    detail = etree.Element("details")
    summary = etree.SubElement(detail, "summary", attrib={"aria-label": label})
    summary.text = locale.split("-")[0].upper()
    panel = etree.SubElement(detail, "div", attrib={"class": "ocf-language-panel"})
    for child in list(nav):
        panel.append(child)
    nav.append(detail)
    return nav


def align_localized_picker(data, relative, locale):
    match, = STAGED_PICKER.finditer(data)
    without_picker = data[:match.start()] + data[match.end():]
    if b"</header>" not in without_picker or b"</head>" not in without_picker:
        raise ValueError(f"Missing localized page shell: {relative}")
    nav = html.fragment_fromstring(match[0], parser=html.HTMLParser(encoding="utf-8"))
    picker = etree.tostring(compact_picker(nav, locale), method="html", encoding="utf-8")
    return without_picker.replace(b"</header>", picker + b"</header>", 1).replace(
        b"</head>", PICKER_CSS + b"</head>", 1
    )


def normalized(body):
    return body.replace(STAGE_ORIGIN + STAGE, OFFICIAL_ORIGIN + b"/").replace(STAGE, b"/")


def only_xpath(doc, expression):
    result, = doc.xpath(expression)
    return result


def copy_without_alias(src, target):
    if Path(src).is_symlink():
        raise ValueError(f"Unexpected symlink in trusted artifact: {src}")
    try:
        os.link(src, target)
    except OSError:
        shutil.copy2(src, target)
    return target


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def open_doc(path):
    return html.document_fromstring(path.read_bytes(), parser=html.HTMLParser(encoding="utf-8"))


def rehearsal(baseline, stage, output, commit):
    resolved = subprocess.check_output(["git", "-C", stage, "rev-parse", "HEAD"], text=True).strip()
    if resolved != commit or subprocess.check_output(["git", "-C", stage, "status", "--porcelain"]):
        raise ValueError("Staging snapshot is not the exact clean reviewed commit")
    if output.exists() or output.is_relative_to(baseline) or output.is_relative_to(stage):
        raise ValueError("Output must be a new directory separate from both inputs")
    config = json.loads((stage / "tools/site-locales.json").read_bytes())
    locales = {k:v for k,v in config["locales"].items() if k != config["default"]}
    if set(locales) != {"es"} or config["default"] != "en-US":
        raise ValueError("This rehearsal authorizes only Spanish as a provisional language")
    if any(p.is_symlink() for root in (baseline, stage/"es") for p in root.rglob("*")):
        raise ValueError("Symlinks are not part of either static site")
    if (baseline/"es").exists() or any((baseline/name).exists() for name in SHARED) or (baseline/"locale-switch-preview.css").exists():
        raise ValueError("Unexpected collision with the English release tree")
    for path in RELEASE_INPUTS:
        if not (baseline/path).is_file() or digest(baseline/path) != digest(stage/path):
            raise ValueError(f"Staging changed official content input: {path}")
    try:
        shutil.copytree(baseline, output, copy_function=copy_without_alias)
        for name in SHARED:
            (output/name).write_bytes(normalized((stage/name).read_bytes()))
        (output/"locale-switch-preview.css").write_text(CSS, encoding="utf-8")
        localized = list((stage/"es").rglob("index.html"))
        extra = stage/"es/listening/stereo-check/index.html"
        # The Spanish How It Works page links to this supplementary stereo
        # exercise. English keeps its existing equivalent anchor, not a new URL.
        if extra not in localized or not open_doc(extra).xpath("//*[@id='stereo-test']"):
            raise ValueError("Missing Spanish stereo exercise")
        if not open_doc(baseline/"listening/index.html").xpath("//*[@id='stereo-test']"):
            raise ValueError("Missing English stereo exercise anchor")
        localized.remove(extra)
        if len(localized) != 89:
            raise ValueError("Expected the complete tested Spanish route inventory")
        pairs = []
        for source in sorted(localized):
            relative = source.relative_to(stage/"es")
            old_en = baseline/relative
            if not old_en.is_file():
                raise ValueError(f"Spanish route has no published English counterpart: {relative}")
            old = old_en.read_bytes()
            fallback = open_doc(stage/relative)
            nav = only_xpath(fallback, "//*[@id='ocf-staging-language']")
            for label in nav.xpath("./span"):
                nav.remove(label)
            script = only_xpath(fallback, "//script[@data-locale-config]")
            cfg = json.loads(normalized(script.get("data-locale-config").encode()))
            expected = "/es/" + relative.as_posix().removesuffix("index.html")
            if cfg["targets"].get("es") != expected:
                raise ValueError(f"Bad language route pair for {relative}")
            marker = only_xpath(open_doc(source), "//meta[@name='robots']")
            if "noindex" not in marker.get("content", ""):
                raise ValueError(f"Missing provisional noindex for {relative}")
            head_slot = b"<head>"
            nav_slot = b"</header>"
            if old.count(head_slot) != 1 or old.count(nav_slot) < 1 or b"data-locale-config" in old:
                raise ValueError(f"English page shell does not match runtime insertion: {relative}")
            injection = (HEAD+PICKER_CSS+
                         normalized(etree.tostring(script, method="html", encoding="utf-8"))+TAIL)
            picker = NAV+normalized(etree.tostring(compact_picker(nav, "en-US"), method="html", encoding="utf-8"))+END
            changed = old.replace(head_slot, head_slot+injection, 1).replace(nav_slot,picker+nav_slot,1)
            if changed.replace(injection,b"",1).replace(picker,b"",1) != old:
                raise ValueError(f"Existing English HTML changed: {relative}")
            target = output/relative
            target.unlink()  # Detach the hardlink before writing English navigation.
            target.write_bytes(changed)
            pairs.append(relative.as_posix())
        for source in (stage/"es").rglob("*"):
            if not source.is_file():
                continue
            target = output/source.relative_to(stage)
            target.parent.mkdir(parents=True, exist_ok=True)
            data = source.read_bytes()
            if source.suffix in TEXT:
                data = normalized(data)
            if source.suffix == ".html":
                data = data.replace("Sitio de pruebas · Traducción provisional".encode(),
                                    "Traducción provisional".encode())
                if source != extra:  # Standalone stereo exercise has no shared header.
                    data = align_localized_picker(data, source.relative_to(stage), "es")
                if STAGE in data:
                    raise ValueError(f"Staging URL survived: {source.relative_to(stage)}")
            target.write_bytes(data)
        for path in RELEASE_INPUTS:
            assert digest(baseline/path) == digest(output/path)
        proof = {"mode":"rehearsal-no-deploy","stage_commit":commit,
                 "routes":len(pairs),"locale":"es","english_non_navigation_unchanged":True,
                 "app_input_sha256":{path:digest(output/path) for path in RELEASE_INPUTS}}
        print(json.dumps(proof,ensure_ascii=False,sort_keys=True))
        return proof
    except BaseException:
        shutil.rmtree(output)
        raise


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("baseline","stage","output"):
        p.add_argument(key,type=lambda name:Path(name).resolve())
    p.add_argument("stage_commit")
    args=p.parse_args()
    rehearsal(args.baseline,args.stage,args.output,args.stage_commit)
