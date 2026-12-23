"""Compose a no-deploy PT-BR preview against exact compact production EN/ES."""
import argparse
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urljoin, urlsplit

from lxml import html
from check_website_locale_input_parity import verify_shared_inputs
from rehearse_website_locale_rollout import (
    RELEASE_INPUTS, STAGE, TEXT, copy_without_alias, digest, normalized,
)

PT = "pt-BR"
LABEL = "Português (Brasil)"
RUNTIME = "staging-language.js"
CSS = "locale-switch-preview.css"
STEREO = "es/listening/stereo-check/index.html"
EXPERIMENT = "experiments/shared-clips-test/index.html"
ATTR = re.compile(rb'\bdata-locale-config=(["\'])(?P<value>.*?)\1')


def one(items):
    item, = items
    return item


def doc(data):
    return html.document_fromstring(data, parser=html.HTMLParser(encoding="utf-8"))


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected regular artifact directory")
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or (not path.is_dir() and not path.is_file()):
            raise ValueError(f"Nonregular artifact member: {path}")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = digest(path)
    return result


def fingerprint(files):
    return sha256(json.dumps(files, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":")).encode()).hexdigest()


def require_source(source, revision):
    def git(*args):
        return subprocess.check_output(["git", "-C", source, *args], text=True).strip()
    if (not re.fullmatch(r"[0-9a-f]{40}", revision) or git("rev-parse", "HEAD") != revision
            or git("status", "--porcelain")):
        raise ValueError("Need the exact verified clean staging source revision")
    registry = json.loads((source / "tools/site-locales.json").read_bytes())
    # The published static preview retains the EN/ES generator registry.
    # Check the emitted Portuguese registry on every generated route below.
    if registry["default"] != "en-US" or set(registry["locales"]) != {"en-US", "es"}:
        raise ValueError("Unexpected baseline website locale registry")
    pt = registry.get("privateLocales", {}).get(PT)
    if pt is not None and (pt["path"] != "pt-br" or pt["browserBases"]):
        raise ValueError("Unexpected Brazilian Portuguese locale registry")


def targets(relative):
    route = relative.removesuffix("index.html")
    return {"en-US": "/" + route, "es": "/es/" + route, PT: "/pt-br/" + route}


def verified_control(page, locale, expected):
    script = one(page.xpath("//head/script[@data-locale-config]"))
    config = json.loads(script.get("data-locale-config"))
    if (config["current"] != locale or config["fallback"] != "en-US" or
            config["targets"] != expected or set(config["locales"]) != set(expected) or
            not script.get("src", "").startswith("/" + RUNTIME + "?")):
        raise ValueError(f"Unexpected language runtime/route targets for {locale}")
    if PT in expected and config["locales"][PT] != {"browserBases": [], "home": "/pt-br/"}:
        raise ValueError("Portuguese browser selection must use exact locale only")
    panel = one(page.xpath("//header[contains(@class,'site-header')]/nav[@id='ocf-staging-language']/details"))
    one(panel.xpath("./summary[@aria-label]"))
    options = [n.get("value") for n in panel.xpath(".//form[@data-ocf-language-picker]//select/option")]
    links = [(n.get("lang"), n.get("href")) for n in panel.xpath(".//noscript/a")]
    if options != ["auto", *expected] or links != list(expected.items()):
        raise ValueError("Picker options or no-script links do not match verified routes")
    return config


def add_target(original, relative, locale):
    all_targets = targets(relative)
    existing = {k: all_targets[k] for k in ("en-US", "es")}
    config = verified_control(doc(original), locale, existing)
    attr = one(list(ATTR.finditer(original)))
    config["targets"][PT] = all_targets[PT]
    config["locales"][PT] = {"browserBases": [], "home": "/pt-br/"}
    value = escape(json.dumps(config, ensure_ascii=False, separators=(",", ":")), quote=True).encode()
    body = original[:attr.start("value")] + value + original[attr.end("value"):]
    select = one(list(re.finditer(
        rb'</select>(?=</label><button[^>]*>[^<]*</button></form><noscript>)', body)))
    option = f'<option value="{PT}" lang="{PT}">{LABEL}</option>'.encode()
    body = body[:select.start()] + option + body[select.start():]
    sp = one(list(re.finditer(rb'<a\b(?=[^>]*\blang="es")(?=[^>]*\bhref="' +
                             re.escape(existing["es"].encode()) + rb'")[^>]*>[^<]*</a>(?=</noscript>)', body)))
    link = f'<a href="{all_targets[PT]}" lang="{PT}">{LABEL}</a>'.encode()
    body = body[:sp.end()] + link + body[sp.end():]
    restored = body.replace(option, b"", 1).replace(link, b"", 1)
    changed = one(list(ATTR.finditer(restored)))
    if restored[:changed.start("value")] + attr["value"] + restored[changed.end("value"):] != original:
        raise ValueError(f"Existing page changed outside language control: {relative}")
    verified_control(doc(body), locale, all_targets)
    return body


def pt_page(body, relative):
    page = doc(body)
    directives = page.xpath("//head/meta[@name='robots']")
    robots = directives[0].get("content", "").lower() if len(directives) == 1 else ""
    if (page.get("lang") != PT or not page.get("data-ocf-private-preview") or
            "noindex" not in robots.replace(" ", "").split(",")):
        raise ValueError(f"Missing Portuguese rehearsal marker/noindex: {relative}")
    if relative == EXPERIMENT:
        if page.xpath("//script[@data-locale-config]|//*[@id='ocf-staging-language']"):
            raise ValueError("Standalone experiment gained a shared picker")
    else:
        verified_control(page, PT, targets(relative))


def bind_official_smart_play(body, baseline, relative):
    """Reuse the existing production worker install identity, not staging's query."""
    portuguese = doc(body).xpath("//script[@data-ocf-smart-play]")
    if not portuguese:
        return body
    pt = one(portuguese)
    original = one(doc((baseline / relative).read_bytes()).xpath("//script[@data-ocf-smart-play]"))
    route = "/" + relative.removesuffix("index.html")
    staged_src = pt.get("src")
    staged_worker = pt.get("data-service-worker")
    worker = urljoin(route, original.get("data-service-worker"))
    src = urljoin(route, original.get("src"))
    if (urlsplit(src).path != "/assets/js/smart-play/bootstrap.js" or
            urlsplit(worker).path != "/ocf-smart-worker.mjs" or
            urlsplit(staged_src).path != urlsplit(src).path or
            urlsplit(staged_worker).path != urlsplit(worker).path or
            pt.get("data-session-key-edition") != original.get("data-session-key-edition")):
        raise ValueError(f"Smart Play identity differs from approved production: {relative}")
    for key, old, new in (("src", staged_src, src), ("data-service-worker", staged_worker, worker)):
        token = f'{key}="{old}"'.encode()
        if body.count(token) != 1:
            raise ValueError(f"Unexpected Smart Play markup: {relative}")
        body = body.replace(token, f'{key}="{new}"'.encode(), 1)
    return body


def rehearse(baseline, stage, source, out, *, stage_commit, baseline_sha256, stage_sha256):
    baseline, stage, source, out = (p.resolve() for p in (baseline, stage, source, out))
    if out.exists() or any(out.is_relative_to(p) for p in (baseline, stage, source)):
        raise ValueError("Output must be new and outside all inputs")
    require_source(source, stage_commit)
    base, staged = inventory(baseline), inventory(stage)
    if fingerprint(base) != baseline_sha256 or fingerprint(staged) != stage_sha256:
        raise ValueError("Unreviewed baseline or staging artifact digest")
    if any(n.startswith("pt-br/") for n in base):
        raise ValueError("Existing production Portuguese must not be overwritten")
    try:
        shared_inputs = verify_shared_inputs(baseline, stage)
    except ValueError as exc:
        raise ValueError(f"Production/stage contract differs: {exc}") from exc
    for name, verified_digest in shared_inputs.items():
        if base.get(name) != verified_digest or staged.get(name) != verified_digest:
            raise ValueError(f"Production/stage contract differs: {name}")
    for n in (RUNTIME, CSS):
        if n not in base or base[n] != staged.get(n):
            raise ValueError(f"Production/stage contract differs: {n}")
    if not doc((baseline / STEREO).read_bytes()).xpath("//*[@id='stereo-test']"):
        raise ValueError("Missing existing Spanish stereo exercise")
    pt_files = [n for n in staged if n.startswith("pt-br/")]
    pt_pages = {n.removeprefix("pt-br/") for n in pt_files if n.endswith(".html")}
    if len(pt_pages) != 90 or EXPERIMENT not in pt_pages or any(not n.endswith("index.html") for n in pt_pages):
        raise ValueError("Unexpected Portuguese stage route inventory")
    localized_registry = "pt-br/practice-assets/data/smart-play/registry.json"
    if staged.get(localized_registry) != base["assets/data/smart-play/registry.json"]:
        raise ValueError("Portuguese Smart Play practice registry differs from official authority")
    nav = {}
    pt_markup = {}
    for relative in sorted(pt_pages):
        markup = normalized((stage / "pt-br" / relative).read_bytes())
        pt_page(markup, relative)
        pt_markup["pt-br/" + relative] = bind_official_smart_play(markup, baseline, relative)
        if relative != EXPERIMENT:
            for locale, name in (("en-US", relative), ("es", "es/" + relative)):
                if name not in base:
                    raise ValueError(f"Existing official counterpart missing: {name}")
                nav[name] = add_target((baseline / name).read_bytes(), relative, locale)
    locale_files = {}
    try:
        shutil.copytree(baseline, out, copy_function=copy_without_alias)
        for name, data in nav.items():
            dest = out / name
            dest.unlink()
            dest.write_bytes(data)
        for name in pt_files:
            dest = out / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.suffix in TEXT:
                data = pt_markup.get(name)
                if data is None:
                    data = normalized((stage / name).read_bytes())
                if STAGE in data:
                    raise ValueError(f"Staging origin survived: {name}")
                dest.write_bytes(data)
            else:
                copy_without_alias(stage / name, dest)
            locale_files[name] = digest(dest)
        expected = base | {p: sha256(b).hexdigest() for p, b in nav.items()} | locale_files
        actual = inventory(out)
        if actual != expected or inventory(baseline) != base:
            raise ValueError("Existing baseline or non-navigation output changed")
        return {"mode": "rehearsal-no-deploy", "stage_commit": stage_commit,
                "baseline_sha256": baseline_sha256, "stage_sha256": stage_sha256,
                "output_sha256": fingerprint(actual), "pt_noindex_pages": len(pt_pages),
                "existing_nav_only_pages": len(nav), "spanish_stereo_unchanged": True,
                "app_input_sha256": {name: base[name] for name in RELEASE_INPUTS}}
    except BaseException:
        shutil.rmtree(out)
        raise


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    modes.add_parser("digest").add_argument("artifact", type=Path)
    cmd = modes.add_parser("rehearse")
    for option in ("baseline", "stage", "source", "out"):
        cmd.add_argument(option, type=Path)
    for option in ("baseline-sha256", "stage-sha256", "stage-commit"):
        cmd.add_argument("--" + option, required=True)
    args = vars(p.parse_args())
    if args.pop("mode") == "digest":
        print(fingerprint(inventory(args["artifact"])))
    else:
        print(json.dumps(rehearse(**args), ensure_ascii=False, sort_keys=True))
