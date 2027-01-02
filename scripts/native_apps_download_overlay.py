"""Admit only reviewed installer paragraphs after the pinned multilingual artifact.

Keep all previous content and locale receipts intact. This overlay never edits
the source artifact, headings, shell, runtime assets, or other routes. The
existing Pages deployment job remains gated separately.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil

from lxml import html

from build_public_site import render_markdown
from rehearse_pt_br_official_rollout import fingerprint, inventory
from rehearse_website_locale_rollout import copy_without_alias
from review_native_installer_links import PLATFORMS, names, published_floors


ROUTES = {
    "en-US": "native-apps/index.html",
    "es": "es/native-apps/index.html",
    "pt-BR": "pt-br/native-apps/index.html",
}
SECTION_BOUNDS = {
    "android": ("download-directly-from-github", "closed-alpha-on-google-play", 3, 3),
    "linux": ("linux", "windows", 2, 2),
    "windows": ("windows", "macos", 2, 2),
    "iphone": ("iphone-and-ipad", "keep-your-data-when-updating", 2, 2),
}
RELEASE = "https://github.com/ocfproject-org/ocf-app/releases/download/"
SIDESTORE = "https://docs.sidestore.io/docs/installation"
LABS_RELEASES = "https://github.com/ocfproject-org/ocf-app-labs/releases"
ARTICLE = re.compile(rb'<article class="docs-content">.*?</article>', re.S)


def asset(version, name):
    return f"{RELEASE}v0.1.0-alpha.{version}/{name}"


def links_for(version, name, checksum):
    return [asset(version, name), asset(version, checksum)]


def old_links():
    v = 238
    a = f"ocf-preview_0.1.0-alpha.{v}"
    return {
        "android": links_for(v, a + "_android_arm64.apk", "SHA256SUMS-android.txt"),
        "linux": links_for(v, a + "_linux_amd64.deb", "SHA256SUMS-linux.txt"),
        "windows": links_for(v, a + "_windows-x64.zip", "SHA256SUMS-windows.txt"),
        "iphone": [asset(v, a + "_iphoneos_arm64_personal-signing.ipa"),
                   asset(v, "INSTALL-iphone.txt"), asset(v, "SHA256SUMS-ios.txt")],
    }


PIN_PATH = Path(__file__).resolve().parents[1] / "docs/localization/native-apps-release-pins.json"


def read_pins(path=PIN_PATH):
    pins = json.loads(path.read_bytes())
    if (not isinstance(pins, dict) or set(pins) != set(PLATFORMS)
            or any(type(v) is not int or not 1 <= v <= 999999999 for v in pins.values())
            or pins["android-arm64"] != pins["android-x64"]):
        raise ValueError("Invalid explicit installer release pins")
    return pins


def new_links():
    pins = read_pins()
    pairs = {slot: links_for(v, *names(slot, v)) for slot, v in pins.items()}
    return {
        "android": pairs["android-arm64"] + pairs["android-x64"] + pairs["android-armv7"] + [LABS_RELEASES],
        "linux": pairs["linux-deb"],
        "windows": pairs["windows-setup"] + pairs["windows-zip"],
        "iphone": [pairs["iphone-ipa"][0], SIDESTORE, pairs["iphone-ipa"][1]],
    }


def read_plan(path):
    plan = json.loads(path.read_bytes())
    if (set(plan) != {"enabled", "baseline_tree_sha256", "locales", "sections"}
            or type(plan["enabled"]) is not bool
            or not re.fullmatch(r"[0-9a-f]{64}", plan["baseline_tree_sha256"])
            or plan["locales"] != list(ROUTES)
            or set(plan["sections"]) != set(ROUTES)):
        raise ValueError("Invalid explicit native-installer overlay plan")
    for locale, sections in plan["sections"].items():
        if set(sections) != set(SECTION_BOUNDS):
            raise ValueError(f"Unexpected installer section inventory: {locale}")
        for section, text in sections.items():
            if not isinstance(text, str) or not text.strip() or "{{" in text:
                raise ValueError(f"Unresolved installer copy: {locale}/{section}")
            check_fragment(render_markdown(text).encode(), new_links()[section])
    if published_floors(plan) != read_pins():
        raise ValueError("Installer copy differs from explicit reviewed release pins")
    return plan


def check_fragment(data, expected):
    # Markdown renderer escapes raw HTML. Only paragraphs and inline
    # presentation/link tags may appear in these selected installer bodies.
    fragment = html.fragment_fromstring(data, create_parent="div",
                                        parser=html.HTMLParser(encoding="utf-8"))
    if not len(fragment) or any(child.tag != "p" for child in fragment):
        raise ValueError("Installer update must contain only paragraph blocks")
    for node in fragment.iterdescendants():
        if node.tag not in {"p", "a", "strong", "em", "code"}:
            raise ValueError("Unexpected installer markup")
        if node.attrib and (node.tag != "a" or set(node.attrib) != {"href"}):
            raise ValueError("Unexpected installer markup attributes")
    links = fragment.xpath(".//a/@href")
    if links != expected:
        raise ValueError(f"Installer links changed: {links!r}")
    if b"/ocf-website-staging/" in data:
        raise ValueError("Staging mount leaked into installer copy")


def only(matches, label):
    matches = list(matches)
    if len(matches) != 1:
        raise ValueError(f"Expected one installer {label}")
    return matches[0]


def heading(article, identity, level):
    tag = f"h{level}".encode()
    pattern = rb"<" + tag + rb' id="' + re.escape(identity.encode()) + rb'">.*?</' + tag + rb">"
    return only(re.finditer(pattern, article, re.S), "heading " + identity)


def patch_page(data, sections):
    article = only(ARTICLE.finditer(data), "article")
    before = article[0]
    after = before
    for section, (first, last, first_level, last_level) in SECTION_BOUNDS.items():
        start = heading(after, first, first_level).end()
        end = heading(after, last, last_level).start()
        if start >= end:
            raise ValueError("Installer section ordering changed")
        old = after[start:end].strip()
        new = render_markdown(sections[section]).encode()
        check_fragment(old, old_links()[section])
        check_fragment(new, new_links()[section])
        after = after[:start] + b"\n" + new + b"\n" + after[end:]
    updated = data[:article.start()] + after + data[article.end():]
    # Compare exact bytes outside the only permitted article.
    replaced = only(ARTICLE.finditer(updated), "updated article")
    if updated[:replaced.start()] != data[:article.start()] or updated[replaced.end():] != data[article.end():]:
        raise ValueError("Installer shell changed")
    return updated


def compose(plan, baseline, out):
    if baseline.is_symlink() or out.is_symlink():
        raise ValueError("Installer artifacts must be regular directories")
    baseline, out = baseline.resolve(), out.resolve()
    if out.exists() or out.is_relative_to(baseline):
        raise ValueError("Installer output must be a fresh separate directory")
    before = inventory(baseline)
    if fingerprint(before) != plan["baseline_tree_sha256"]:
        raise ValueError("Only the freshly admitted practice UI tree may be extended")
    updates = {}
    for locale, route in ROUTES.items():
        if route not in before:
            raise ValueError(f"Missing admitted installer route: {route}")
        updates[route] = patch_page((baseline / route).read_bytes(), plan["sections"][locale])
    try:
        shutil.copytree(baseline, out, copy_function=copy_without_alias)
        for route, data in updates.items():
            target = out / route
            target.unlink()
            target.write_bytes(data)
        expected = before | {name: sha256(data).hexdigest() for name, data in updates.items()}
        if inventory(baseline) != before or inventory(out) != expected:
            raise ValueError("Unapproved artifact path or baseline changed")
        if {name for name in expected if before[name] != expected[name]} != set(ROUTES.values()):
            raise ValueError("Exactly the three installer routes must change")
    except BaseException:
        if out.exists():
            shutil.rmtree(out)
        raise
    return {"baseline_tree_sha256": fingerprint(before),
            "output_tree_sha256": fingerprint(expected),
            "changed_routes": {name: expected[name] for name in sorted(updates)},
            "unchanged_files": len(before) - len(updates)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("baseline", nargs="?", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args()
    plan = read_plan(args.plan)
    if args.baseline is None and args.output is None:
        print(f"enabled={str(plan['enabled']).lower()}")
    elif args.baseline is not None and args.output is not None:
        print(json.dumps(compose(plan, args.baseline, args.output), sort_keys=True))
    else:
        parser.error("provide both baseline and output, or neither")


if __name__ == "__main__":
    main()
