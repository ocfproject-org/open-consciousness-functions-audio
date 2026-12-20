"""Build the complete Brazilian Portuguese Install and device help preview, never Pages."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit

from build_public_site import _slug, render_markdown
from es_onboarding_preview import HEADINGS, LINK, PUBLIC, install_messages
from es_privacy_preview import compile_privacy
from knowledge_base import PAGES, h
from preview_es_learn import DATA, ROOT, read, require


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


def render(output, *, listening=False, learn=False, contribution=False, theme=False, affirmation_stage=None):
    output = Path(output).resolve()
    require(not output.is_relative_to(ROOT) and not output.exists() and output.parent.is_dir(),
            "private pt-BR output must be a new directory outside the checkout")
    require(not learn or listening, "pt-BR Learn preview requires the listening guidance")
    pages = docs_projection()
    audio = None
    if listening:
        from es_listening_preview import compile_listening
        from es_stereo_preview import ROUTE as stereo_route, compile_stereo

        pages["listening"] = compile_listening(ROOT, DRAFTS, pages, portuguese=True)
        title, widget, audio = compile_stereo(ROOT, DRAFTS)
        back = h(read(DRAFTS / "shell-messages.json")["messages"]["nav.listening"][1])
        pages[stereo_route] = (title, f'<h1>{h(title)}</h1>{widget}<p><a href="../">{back}</a></p>')
        for route in ROUTES:
            title, html = pages[route]
            target = posixpath.relpath("listening", route) + "/"
            html = html.replace("https://ocfproject.org/listening/", target)
            pages[route] = title, html
    if learn:
        from pt_br_learn_projection import compile_learn

        _, records, copy, msg, draw = compile_learn(DATA, DRAFTS)
        localized = draw()
        for (route, title), key in zip(PAGES, ("learn", "glossary", "faq", "sources", "miranon")):
            pages[route] = msg("nav." + key, title), f'<p>{h(copy["preview.cue-guidance"])}</p>{localized[route]}'

        def remap(html, route):
            def replace(m):
                url = urlsplit(m[1])
                dest = url.path.strip("/")
                if dest not in localized:
                    return m[0]  # Preserve exact English player and publication links.
                href = posixpath.relpath(dest, route) + "/"
                if url.fragment:
                    href += "#" + url.fragment
                return f'href="{h(href)}"'
            return re.sub(r'href="(https://ocfproject.org/[^"]*)"', replace, html)

        pages = {route: (title, remap(body, route)) for route, (title, body) in pages.items()}
        old = 'visible + (visible === 1 ? " entry" : " entries")'
        learn_script = (ROOT / "site/assets/js/knowledge-base.js").read_text(encoding="utf-8")
        require(learn_script.count(old) == 1, "English Learn runtime changed")
        one, many = (json.dumps(" " + copy[k], ensure_ascii=False)
                     for k in ("preview.count-one", "preview.count-many"))
        learn_script = learn_script.replace(old, f"visible + (visible === 1 ? {one} : {many})")
    if contribution:
        from es_contribution_preview import ROUTE as contribution_route, compile_contribution

        title, body, feedback_script = compile_contribution(ROOT, DRAFTS, onboarding=True, portuguese=True)
        pages[contribution_route] = title, body
    theme_trigger = theme_dialog = ""
    if theme:
        from es_theme_preview import compile_theme

        theme_trigger, theme_dialog, theme_script = compile_theme(ROOT, DRAFTS)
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
    if listening:
        labels["listening"] = shell_text("nav.listening", "Listening Guide")
    if learn:
        labels["learn"] = shell_text("nav.learn", "Learn")
    if contribution:
        labels[contribution_route] = h(pages[contribution_route][0])
    nav_name = shell_text("nav.aria-label", "Main navigation")
    skip = shell_text("shell.skip-link", "Skip to content")
    banner = h(strings["preview.banner"])

    def page(title, content, css, extra_head=""):
        return (
            f'<!doctype html>\n<html lang="pt-BR" {MARKER}><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="robots" content="noindex, nofollow, noarchive">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
            'script-src \'self\'; style-src \'self\'; base-uri \'none\'; form-action \'none\'">'
            f'<link rel="stylesheet" href="{css}main.css"><link rel="stylesheet" href="{css}website.css">'
            f'{extra_head}<title>{h(title)} · OCF</title></head><body>{content}</body></html>\n'
        )

    with TemporaryDirectory(prefix=".ocf-pt-br-install-", dir=output.parent) as tmp:
        stage = Path(tmp)
        assets = stage / ROUTE_PREFIX / "assets"
        assets.mkdir(parents=True)
        for name in ("main.css", "website.css"):
            (assets / name).write_bytes((ROOT / "site/assets/css" / name).read_bytes())
        if audio is not None:
            (assets / "stereo-check.js").write_text(audio, encoding="utf-8")
            (assets / "stereo-no-script.css").write_bytes(b".stereo-controls { display: none !important; }\n")
        if learn:
            (assets / "learn.js").write_text(learn_script, encoding="utf-8")
            (assets / "knowledge-base.css").write_bytes((ROOT / "site/assets/css/knowledge-base.css").read_bytes())
        if theme:
            (assets / "theme-preferences.js").write_text(theme_script, encoding="utf-8")
        if contribution:
            (assets / "feedback.js").write_text(feedback_script, encoding="utf-8")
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
                f'<nav aria-label="{nav_name}"><ul>{"".join(nav_links)}</ul></nav>{theme_trigger}'
                f'<main id="main" class="docs-content"><p>{banner}</p>{body}</main>'
            )
            head = '<meta name="theme-color" content="#101a22">' if theme else ""
            if audio is not None and route == stereo_route:
                content += f'<script src="{depth}assets/stereo-check.js" defer></script>'
                head += f'<noscript><link rel="stylesheet" href="{depth}assets/stereo-no-script.css"></noscript>'
            if learn and (route == "learn" or route.startswith("learn/")):
                content += f'<script src="{depth}assets/learn.js" defer></script>'
                head += f'<link rel="stylesheet" href="{depth}assets/knowledge-base.css">'
            if contribution and route == contribution_route:
                content += f'<script src="{depth}assets/feedback.js" defer></script>'
            if theme:
                content += theme_dialog + f'<script src="{depth}assets/theme-preferences.js" defer></script>'
            (target / "index.html").write_text(page(title, content, depth + "assets/", head), encoding="utf-8")
        if affirmation_stage is not None:
            from pt_br_affirmation_preview import install
            install(ROOT, stage / ROUTE_PREFIX, affirmation_stage)
        home = f'<main><p>{banner}</p><a href="{ROUTE_PREFIX}/native-apps/">{labels["native-apps"]}</a></main>'
        (stage / "index.html").write_text(page("Prévia dos guias de instalação", home, ROUTE_PREFIX + "/assets/"), encoding="utf-8")
        (stage / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        os.rename(stage, output)
    result = {"locale": "pt-BR", "published": False, "pages": len(pages)}
    if learn:
        result["learn_records"] = records
    if contribution:
        result["contribution_guide"] = True
    if theme:
        result["theme_preferences"] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-listening-guide", action="store_true")
    parser.add_argument("--include-learn", action="store_true")
    parser.add_argument("--include-contribution-guide", action="store_true")
    parser.add_argument("--include-theme-preferences", action="store_true")
    parser.add_argument("--include-affirmations-from", type=Path, help="Generated English site for the private Portuguese affirmation routes")
    args = parser.parse_args()
    print(json.dumps(render(args.output, listening=args.include_listening_guide, learn=args.include_learn,
                            contribution=args.include_contribution_guide, theme=args.include_theme_preferences, affirmation_stage=args.include_affirmations_from), ensure_ascii=False))


if __name__ == "__main__":
    main()
