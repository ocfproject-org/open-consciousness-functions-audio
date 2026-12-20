"""Compile the complete Spanish Learn draft for a loopback-only preview.

This is deliberately not an input to build_public_site or Pages. It does not
generate a site locale selector, public links/feeds, or any audio artifacts.
"""
import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
from posixpath import relpath
from string import Formatter
from tempfile import TemporaryDirectory

from knowledge_base import PAGES, directory, h, visitor_data


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs/website/knowledge-base.json"
DRAFT = ROOT / "docs/localization/drafts/es"
SOURCE_SHA = "c1a5a9dfb7b56242e83cfe1e8bbd619ba10e4bbc0c283bf8f666664d57156894"
PREVIEW_PATH = "_preview-es-learn"
MARKER = 'data-ocf-private-preview="es-learn"'
PUBLIC = "https://ocfproject.org/"
GROUPS = {
    "concepts": ("learn-concepts", 154),
    "faq": ("learn-faq", 95),
    "practical_tips": ("learn-practical-tips", 23),
    "miranon_levels": ("learn-miranon-levels", 50),
    "sources": ("learn-sources", 130),
}
FIELDS = {
    "concepts": {"title", "definition", "aliases"},
    "faq": {"question", "answer"},
    "practical_tips": {"title", "text"},
    "miranon_levels": {"description", "color", "theme"},
    "sources": {"kind", "summary"},
}
CONDITIONAL_UNUSED = {"access.alternative", "access.no-public-link",
                      "access.publisher", "retrieval.editorial"}
HELD = {"loosh", "locale-3", "m-band", "expand-app", "kepple-focus",
        "real-time-zone", "monroe-institute"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_header(document, name, *, with_digest=True, locale="es"):
    require(
        document.get("schemaVersion") == 1
        and document.get("locale") == locale
        and document.get("sourceLocale") == "en-US"
        and document.get("status") == "translation-draft",
        f"{name}: wrong locale draft header",
    )
    if with_digest:
        require(
            document.get("sourcePath") == "docs/website/knowledge-base.json"
            and document.get("sourceSha256") == SOURCE_SHA,
            f"{name}: wrong English source fingerprint",
        )


def text(value):
    return isinstance(value, str) and bool(value.strip())


def load_projection(data_path=DATA, drafts=DRAFT, *, locale="es", sources=None, label_file=None):
    """Check 100% ID/field coverage before creating a display-only projection."""
    require(hashlib.sha256(data_path.read_bytes()).hexdigest() == SOURCE_SHA,
            "English Learn source changed; reconcile Spanish IDs and source text first")
    original = visitor_data(data_path)
    data = deepcopy(original)
    if label_file is None:
        label_file = read(drafts / "learn-labels.json")
    sources = sources or {}
    require(label_file["sourceSha256"] == SOURCE_SHA, "unrecognized Learn label source")
    labels = label_file["labels"]
    coverage = {}
    for group, (name, count) in GROUPS.items():
        payload = sources.get(name) or read(drafts / f"{name}.json")
        check_header(payload, name, locale=locale)
        rows = data[group]
        translated = payload["translations"]
        require(payload["group"] == group and payload["sourceRecordCount"] == count
                and len(rows) == count and set(translated) == {r["id"] for r in rows},
                f"{name}: draft does not cover every canonical public ID")
        if group == "concepts":
            require(not (HELD & translated.keys()), "rights-held Learn concepts are not previewable")
        for row in rows:
            ident = row["id"]
            change = translated[ident]
            allowed = FIELDS[group].copy()
            if group == "concepts" and "practice" in row:
                allowed.add("practice")
            if group == "sources" and "accessibleAlternativeLabelsByIndex" in change:
                allowed.add("accessibleAlternativeLabelsByIndex")
            require(isinstance(change, dict) and change.keys() == allowed,
                    f"{name}:{ident}: missing or unapproved localizable fields")
            for key, val in change.items():
                if key == "aliases":
                    require(isinstance(val, list) and all(text(alias) for alias in val),
                            f"{name}:{ident}: invalid display aliases")
                    row["display_aliases"] = val
                elif key == "accessibleAlternativeLabelsByIndex":
                    require(isinstance(val, dict), f"{name}:{ident}: invalid alternative labels")
                    for index, label in val.items():
                        alternatives = row.get("accessible_alternatives", [])
                        require(index.isascii() and index.isdigit()
                                and int(index) < len(alternatives)
                                and isinstance(label, dict) and label.keys() == {"label"}
                                and text(label["label"]), f"{name}:{ident}: invalid alternative")
                        alternatives[int(index)]["label"] = label["label"]
                else:
                    require(text(val), f"{name}:{ident}: empty translation")
                    if key == "kind":
                        row["display_label"] = val  # The filter keeps the canonical kind token.
                    elif key == "color":
                        row["display_color"] = val
                    else:
                        row[key] = val
            category = row.get("category") or (row["kind"] if group == "sources" else row.get("color"))
            if category:
                row["display_category"] = labels[category]
            for raw, display in (("classification", "display_label"),
                                 ("provenance_layer", "display_provenance")):
                if raw in row:
                    row[display] = labels[row[raw]]
        coverage[group] = len(rows)

    landing = read(drafts / "learn-start.json")
    check_header(landing, "learn-start", locale=locale)
    start = landing["start_here"]
    require(set(start) == {"title", "text", "links"} and text(start["title"]) and text(start["text"]),
            "invalid Learn landing draft")
    require(all(set(link) == {"title", "url"} and text(link["title"]) for link in start["links"])
            and [link["url"] for link in start["links"]] == [link["url"] for link in data["start_here"]["links"]],
            "Learn landing translation must preserve link identity")
    data["start_here"] = start

    ui = read(drafts / "learn-messages.json")
    check_header(ui, "learn-messages", with_digest=False, locale=locale)
    drafts_by_key = ui["messages"]
    preview = label_file["previewMessages"]
    used = set()

    def route_message(key, english):
        if key in ("entry.function-let-go", "entry.function-offload"):
            return preview[key]
        require(key in drafts_by_key, f"missing Spanish Learn message: {key}")
        values = drafts_by_key[key]
        require(isinstance(values, list) and len(values) == 2
                and values[0] == english and text(values[1]),
                f"English message changed or translation unavailable: {key}")
        placeholders = lambda s: {field for _, field, _, _ in Formatter().parse(s) if field}
        require(placeholders(english) == placeholders(values[1]), f"placeholder mismatch: {key}")
        used.add(key)
        return values[1]

    def rendering():
        pages = directory(data_path, smart_play=False, visitor=data, message=route_message,
                          public_base=PUBLIC)
        require(drafts_by_key.keys() - used == CONDITIONAL_UNUSED,
                f"unexpected unbound Spanish Learn messages: {sorted(drafts_by_key.keys() - used)}")
        return pages

    return data, coverage, preview, route_message, rendering


def render(output, *, data_path=DATA, drafts=DRAFT, onboarding=False, stereo=False, theme=False, listening=False, contribution=False, privacy=False, affirmation_stage=None):
    output = Path(output).resolve()
    require(not output.is_relative_to(ROOT),
            "preview output must be outside the checkout and all public build inputs")
    require(not output.exists() and output.parent.is_dir(),
            "preview output must be a new directory under an existing parent")
    _, coverage, preview, m, render_pages = load_projection(data_path, drafts)
    pages = render_pages()
    require(not (stereo or theme) or onboarding, "interactive preview requires Spanish onboarding and device guides")
    require(not listening or (onboarding and stereo), "Listening Guide requires private device and stereo previews")
    require(not contribution or onboarding, "contribution preview requires Spanish onboarding")
    require(not privacy or onboarding, "Android privacy preview requires Spanish onboarding")
    guide_pages, navigation = {}, lambda route: ""
    banner = preview["preview.banner"]
    if onboarding:
        from es_onboarding_preview import load_onboarding, nav

        guide_pages, labels, banner = load_onboarding(ROOT, drafts, listening_guide=listening)
        navigation = lambda route: nav(route, labels, h, listening_guide=listening, contribution_guide=contribution, privacy_guide=privacy)
    if stereo:
        from es_stereo_preview import ROUTE as stereo_route, compile_stereo

        title, body, stereo_script = compile_stereo(ROOT, drafts)
        device_guides = (("android", "Android"), ("ios", "iPhone y iPad"), ("linux", "Linux"),
                         ("macos", "macOS"), ("windows", "Windows"))
        linked = "".join(
            f'<li><a href="../{os}/">{h(label)}</a></li>' for os, label in device_guides
        )
        guide_pages[stereo_route] = (title, f"<h1>{h(title)}</h1>" + body + f"<ul>{linked}</ul>")
        official_anchor = "https://ocfproject.org/listening/#stereo-test"

        for route, (title, body) in list(guide_pages.items()):
            href = relpath(stereo_route, route) + "/#stereo-test"
            body = body.replace(official_anchor, href)
            if listening:
                survey = relpath("listening", route) + "/#stereo-test"
                body = body.replace(f'href="{survey}"', f'href="{href}"')
            if route.startswith("listening/") and route != stereo_route:
                localized_title = h(guide_pages[stereo_route][0])
                body += f'<p><a href="{href}">{localized_title}</a></p>'
            guide_pages[route] = title, body
    if listening:
        from es_listening_preview import ROUTE as listening_route, compile_listening

        guide_pages[listening_route] = compile_listening(ROOT, drafts, guide_pages)
        for route in pages:
            local = relpath(listening_route, route) + "/"
            pages[route] = pages[route].replace("https://ocfproject.org/listening/", local)
    if contribution:
        from es_contribution_preview import ROUTE as contribution_route, compile_contribution

        title, body, contribution_script = compile_contribution(ROOT, drafts, onboarding=onboarding)
        guide_pages[contribution_route] = title, body
        for route, (title, body) in list(guide_pages.items()):
            local = relpath(contribution_route, route) + "/"
            body = body.replace("https://ocfproject.org/get-involved/", local)
            guide_pages[route] = title, body
    if privacy:
        from es_privacy_preview import ROUTE as privacy_route, compile_privacy

        guide_pages[privacy_route] = compile_privacy(ROOT, drafts)
        for route, (title, body) in list(guide_pages.items()):
            local = relpath(privacy_route, route) + "/"
            body = body.replace("https://ocfproject.org/privacy/", local)
            guide_pages[route] = title, body
    theme_trigger = theme_dialog = ""
    if theme:
        from es_theme_preview import compile_theme

        theme_trigger, theme_dialog, theme_script = compile_theme(ROOT, drafts)

    def appearance(depth):
        if not theme:
            return ""
        return theme_dialog + f'<script src="{depth}assets/theme-preferences.js" defer></script>'

    def base_theme(depth):
        if not theme:
            return ""
        return (f'<meta name="theme-color" content="#101a22">'
                f'<link rel="stylesheet" href="{depth}assets/main.css">')

    phrases = lambda title, fragment: f'<!doctype html>\n<html lang="es" {MARKER}>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="robots" content="noindex, nofollow, noarchive">\n<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'self\'; style-src \'self\'; base-uri \'none\'; form-action \'none\'">\n<title>{h(title)} · OCF</title>\n{fragment}</html>\n'
    with TemporaryDirectory(prefix=".ocf-es-learn-", dir=output.parent) as stage_name:
        stage = Path(stage_name)
        assets = stage / PREVIEW_PATH / "assets"
        assets.mkdir(parents=True)
        for filename in ("website.css", "knowledge-base.css"):
            (assets / filename).write_bytes((ROOT / f"site/assets/css/{filename}").read_bytes())
        script = (ROOT / "site/assets/js/knowledge-base.js").read_text(encoding="utf-8")
        old_count = 'visible + (visible === 1 ? " entry" : " entries")'
        require(script.count(old_count) == 1, "Learn search count changed; review the preview binding")
        one = json.dumps(" " + preview["preview.count-one"], ensure_ascii=False)
        many = json.dumps(" " + preview["preview.count-many"], ensure_ascii=False)
        (assets / "knowledge-base.js").write_text(script.replace(
            old_count, f"visible + (visible === 1 ? {one} : {many})"), encoding="utf-8")
        if stereo:
            (assets / "stereo-check.js").write_text(stereo_script, encoding="utf-8")
            (assets / "stereo-no-script.css").write_bytes(b".stereo-controls { display: none !important; }\n")
        if theme:
            (assets / "theme-preferences.js").write_text(theme_script, encoding="utf-8")
            (assets / "main.css").write_bytes((ROOT / "site/assets/css/main.css").read_bytes())
        if contribution:
            (assets / "spanish-feedback.js").write_text(contribution_script, encoding="utf-8")
            (assets / "feedback-no-script.css").write_bytes(b"[data-feedback-reveal] { display: none !important; }\n")
        nav_keys = ("learn", "glossary", "faq", "sources", "miranon")
        for (route, english), key in zip(PAGES, nav_keys):
            # Only the separate preview namespace is rendered; English paths
            # reached by links continue to point to the actual public site.
            target = stage / PREVIEW_PATH / route
            target.mkdir(parents=True, exist_ok=True)
            depth = "../" * len(Path(route).parts)
            title = m("nav." + key, english)
            body = (
                f'{base_theme(depth)}<link rel="stylesheet" href="{depth}assets/website.css">'
                f'<link rel="stylesheet" href="{depth}assets/knowledge-base.css">'
                f'<body class="documentation-page"><main class="doc-content">'
                f'{navigation(route)}{theme_trigger}<div id="main">'
                f'<p>{h(banner)}</p><p>{h(preview["preview.cue-guidance"])}</p>{pages[route]}</div></main>'
                f'<script src="{depth}assets/knowledge-base.js" defer></script>{appearance(depth)}</body>'
            )
            (target / "index.html").write_text(phrases(title, body), encoding="utf-8")
        for route, (title, fragment) in guide_pages.items():
            target = stage / PREVIEW_PATH / route
            target.mkdir(parents=True, exist_ok=True)
            depth = "../" * len(Path(route).parts)
            local_stereo = stereo and route == stereo_route
            fallback = (f'<noscript><link rel="stylesheet" href="{depth}assets/stereo-no-script.css"></noscript>'
                        if local_stereo else "")
            if contribution and route == contribution_route:
                fallback += f'<noscript><link rel="stylesheet" href="{depth}assets/feedback-no-script.css"></noscript>'
            body = (
                f'{base_theme(depth)}<link rel="stylesheet" href="{depth}assets/website.css">{fallback}'
                f'<body class="documentation-page"><main class="doc-content">'
                f'{navigation(route)}{theme_trigger}<div id="main"><p>{h(banner)}</p>'
                f'{fragment}</div></main>' +
                (f'<script src="{depth}assets/stereo-check.js" defer></script>'
                 if local_stereo else "") + appearance(depth) +
                (f'<script src="{depth}assets/spanish-feedback.js" defer></script>'
                 if contribution and route == contribution_route else "") + '</body>'
            )
            (target / "index.html").write_text(phrases(title, body), encoding="utf-8")
        if affirmation_stage is not None:
            from es_affirmation_preview import install
            install(ROOT, stage / PREVIEW_PATH, affirmation_stage)
        (stage / "index.html").write_text(phrases(
            "Vista previa de Aprende",
            f'<body><main><p>{h(banner)}</p>' +
            (f'<a href="{PREVIEW_PATH}/start/">Empieza aquí</a> · ' if onboarding else "") +
            f'<a href="{PREVIEW_PATH}/learn/">Abrir Aprende</a></main></body>' ,
        ), encoding="utf-8")
        (stage / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        os.rename(stage, output)
    return {"locale": "es", "scope": "Learn, onboarding, stereo check and Listening Guide, staged" if listening else
            "Learn, onboarding and stereo check, staged" if stereo else
            "Learn and onboarding, staged" if onboarding else "Learn-only, staged",
            "published": False, "theme_preferences": theme, "listening_guide": listening,
            "contribution_guide": contribution, "android_privacy_guide": privacy,
            "source_sha256": SOURCE_SHA, "pages": len(pages) + len(guide_pages), "record_counts": coverage}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-onboarding", action="store_true")
    parser.add_argument("--include-stereo-check", action="store_true")
    parser.add_argument("--include-theme-preferences", action="store_true")
    parser.add_argument("--include-listening-guide", action="store_true")
    parser.add_argument("--include-contribution-guide", action="store_true")
    parser.add_argument("--include-android-privacy-guide", action="store_true")
    parser.add_argument("--include-affirmations-from", type=Path, help="Existing generated English site for the isolated Spanish affirmations prototype")
    args = parser.parse_args()
    try:
        print(json.dumps(render(args.output, onboarding=args.include_onboarding, stereo=args.include_stereo_check, theme=args.include_theme_preferences, listening=args.include_listening_guide, contribution=args.include_contribution_guide, privacy=args.include_android_privacy_guide, affirmation_stage=args.include_affirmations_from), ensure_ascii=False, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
