"""Build the complete Brazilian Portuguese Install and device help preview, never Pages."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import posixpath
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit

from build_public_site import _slug, render_markdown
from es_onboarding_preview import HEADINGS, LINK, PUBLIC, install_messages
from es_privacy_preview import compile_privacy
from knowledge_base import h
from preview_es_learn import ROOT, read, require


ROUTE_PREFIX = "_preview-pt-br-install"
MARKER = 'data-ocf-private-preview="pt-br-install"'
DRAFTS = ROOT / "docs/localization/drafts/pt-BR"
PLATFORMS = ("android", "ios", "linux", "macos", "windows")
ROUTES = ("native-apps", "privacy", *(f"listening/{item}" for item in PLATFORMS))


def docs_projection(root=ROOT, drafts=DRAFTS):
    receipt = read(drafts / "onboarding-source.json")
    require(set(receipt["routes"]) == set(ROUTES), "pt-BR Install route inventory changed")
    result = {}
    for route in ROUTES:
        a = (root / "docs/website" / (route + ".md")).read_text(encoding="utf-8")
        b = (drafts / (route + ".md")).read_text(encoding="utf-8")
        require(hashlib.sha256(a.encode("utf-8")).hexdigest() == receipt["routes"][route],
                f"English Install or device source changed: {route}")
        if route == "privacy":
            result[route] = compile_privacy(root, drafts)
            continue
        if route == "native-apps":
            b = install_messages(a, b, require)
        require("{{" not in b, f"pt-BR Install token could not be reconciled: {route}")
        inventory = lambda text: Counter(link[2] for link in LINK.finditer(text))
        require(inventory(a) == inventory(b), f"pt-BR Install or device link changed: {route}")

        def bind(match):
            dest = match[2]
            if dest.startswith("#") or urlsplit(dest).scheme:
                return match[0]
            absolute = urljoin(PUBLIC + route + "/", dest)
            parsed = urlsplit(absolute)
            target = parsed.path.strip("/")
            if parsed.netloc == "ocfproject.org" and target in ROUTES:
                absolute = posixpath.relpath(target, route) + "/"
                if parsed.fragment:
                    absolute += "#" + parsed.fragment
            return match[1] + absolute + match[3]

        original, localized = HEADINGS.findall(a), HEADINGS.findall(b)
        require([len(marks) for marks, _ in original] == [len(marks) for marks, _ in localized],
                f"pt-BR Install or device heading inventory changed: {route}")
        body = render_markdown(LINK.sub(bind, b))
        for (marks, english), (_, label) in zip(original, localized):
            old = f'<h{len(marks)} id="{_slug(label)}">'
            new = f'<h{len(marks)} id="{_slug(english)}">'
            require(body.count(old) == 1, f"pt-BR Install heading binding changed: {label}")
            body = body.replace(old, new, 1)
        result[route] = localized[0][1], body
    return result


def render(output):
    output = Path(output).resolve()
    require(not output.is_relative_to(ROOT) and not output.exists() and output.parent.is_dir(),
            "private pt-BR output must be a new directory outside the checkout")
    pages = docs_projection()
    strings = read(DRAFTS / "install-preview-messages.json")["messages"]
    shell = read(DRAFTS / "shell-messages.json")["messages"]

    def shell_text(key, original):
        expected, translated = shell[key]
        require(expected == original and translated, f"pt-BR shell source changed: {key}")
        return h(translated)

    labels = {
        "native-apps": shell_text("nav.native-apps", "Install OCF apps"),
        "privacy": shell_text("footer.android-privacy", "Android app privacy policy"),
        **{f"listening/{os}": h(strings[f"nav.{os}"]) for os in PLATFORMS},
    }
    nav_name = shell_text("nav.aria-label", "Main navigation")
    skip = shell_text("shell.skip-link", "Skip to content")
    banner = h(strings["preview.banner"])

    def page(title, content, css):
        return (
            f'<!doctype html>\n<html lang="pt-BR" {MARKER}><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="robots" content="noindex, nofollow, noarchive">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
            'style-src \'self\'; base-uri \'none\'; form-action \'none\'">'
            f'<link rel="stylesheet" href="{css}main.css"><link rel="stylesheet" href="{css}website.css">'
            f'<title>{h(title)} · OCF</title></head><body>{content}</body></html>\n'
        )

    with TemporaryDirectory(prefix=".ocf-pt-br-install-", dir=output.parent) as tmp:
        stage = Path(tmp)
        assets = stage / ROUTE_PREFIX / "assets"
        assets.mkdir(parents=True)
        for name in ("main.css", "website.css"):
            (assets / name).write_bytes((ROOT / "site/assets/css" / name).read_bytes())
        for route, (title, body) in pages.items():
            target = stage / ROUTE_PREFIX / route
            target.mkdir(parents=True, exist_ok=True)
            depth = "../" * len(Path(route).parts)
            nav_links = []
            for destination, label in labels.items():
                href = posixpath.relpath(destination, route) + "/"
                current = ' aria-current="page"' if destination == route else ""
                nav_links.append(f'<li><a href="{href}"{current}>{label}</a></li>')
            content = (
                f'<a class="skip-link" href="#main">{skip}</a>'
                f'<nav aria-label="{nav_name}"><ul>{"".join(nav_links)}</ul></nav>'
                f'<main id="main" class="docs-content"><p>{banner}</p>{body}</main>'
            )
            (target / "index.html").write_text(page(title, content, depth + "assets/"), encoding="utf-8")
        home = f'<main><p>{banner}</p><a href="{ROUTE_PREFIX}/native-apps/">{labels["native-apps"]}</a></main>'
        (stage / "index.html").write_text(page("Prévia dos guias de instalação", home, ROUTE_PREFIX + "/assets/"), encoding="utf-8")
        (stage / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        os.rename(stage, output)
    return {"locale": "pt-BR", "published": False, "pages": len(pages)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(render(args.output), ensure_ascii=False))


if __name__ == "__main__":
    main()
