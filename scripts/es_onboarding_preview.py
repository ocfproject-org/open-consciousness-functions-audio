"""Read-only bindings for the private Spanish onboarding preview."""
from collections import Counter
import hashlib
import posixpath
import re
from urllib.parse import urljoin, urlsplit


ROUTES = {
    "start": "start-here", "how-it-works": "how-it-works",
    "native-apps": "native-apps",
    **{f"listening/{os}": f"listening/{os}" for os in ("android", "ios", "linux", "macos", "windows")},
}
PUBLIC = "https://ocfproject.org/"
LINK = re.compile(r"(\[[^\]]+\]\()([^)]+)(\))")
HEADINGS = re.compile(r"^(#{1,4}) (.+)$", re.M)


def load_onboarding(root, drafts, *, listening_guide=False):
    # Import only when requested. This module is never a production input.
    from build_public_site import _slug, render_markdown
    from preview_es_learn import read, require

    receipt = read(drafts / "onboarding-source.json")
    sources = receipt["routes"]
    require(set(sources) == set(ROUTES.values()), "Spanish onboarding route receipt changed")
    labels = read(drafts / "shell-messages.json")["messages"]
    docs = {}
    for route, document in ROUTES.items():
        raw = (root / "docs/website" / (document + ".md")).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(raw).hexdigest() == sources[document],
                f"English onboarding source changed: {document}")
        english = raw.decode("utf-8")
        translated = (drafts / (document + ".md")).read_text(encoding="utf-8")
        if route == "native-apps":
            translated = install_messages(english, translated, require)
        translated = translated.replace("{{function_count}} funciones", "demás funciones")
        require("{{" not in translated, f"unresolved Spanish onboarding token: {document}")
        hrefs = lambda text: Counter(match[2] for match in LINK.finditer(text))
        require(hrefs(english) == hrefs(translated), f"Spanish article links changed: {document}")

        all_routes = set(ROUTES) | {"learn", "learn/glossary", "learn/faq", "learn/sources", "learn/history/miranon"}

        if listening_guide:
            all_routes.add("listening")

        def link(match):
            destination = match[2]
            if destination.startswith("#") or urlsplit(destination).scheme:
                return match[0]
            absolute = urljoin(PUBLIC + route + "/", destination)
            parsed = urlsplit(absolute)
            target_route = parsed.path.strip("/")
            if parsed.netloc == "ocfproject.org" and target_route in all_routes:
                relative = posixpath.relpath(target_route, route) + "/"
                if parsed.fragment:
                    relative += "#" + parsed.fragment
                return match[1] + relative + match[3]
            return match[1] + absolute + match[3]

        translated = LINK.sub(link, translated)
        orig, localized = HEADINGS.findall(english), HEADINGS.findall(translated)
        require([level for level, _ in orig] == [level for level, _ in localized],
                f"Spanish heading structure changed: {document}")
        body = render_markdown(translated)
        for (level, en), (_, es) in zip(orig, localized):
            old = f'<h{len(level)} id="{_slug(es)}">'
            new = f'<h{len(level)} id="{_slug(en)}">'
            require(body.count(old) == 1, f"ambiguous heading identity: {document}/{es}")
            body = body.replace(old, new, 1)
        if route == "how-it-works":
            body = body.replace('<h2 id="what-the-stereo-audio-does">',
                                '<span id="what-you-hear"></span><h2 id="what-the-stereo-audio-does">', 1)
        if route == "start":
            body = body.replace('<h2 id="choose-one-practice">',
                                '<span id="choose-your-path"></span><h2 id="choose-one-practice">', 1)
        docs[route] = (localized[0][1], body)
    return docs, labels, receipt["banner"]


def install_messages(english, translated, require):
    # These positions are bound to the exact upstream English source receipt.
    keys = ("releases", "library", "android-apk", "android-sha", "android-x64-apk", "android-x64-sha",
            "android-testers", "android-play", "privacy", "linux-deb", "linux-sha",
            "windows-setup", "windows-setup-sha", "windows-zip", "windows-sha", "mac-releases", "apple-ipa", "apple-install",
            "apple-sha", "source", "involved")
    urls = [x[2] for x in LINK.finditer(english)]
    require(len(urls) == len(keys), "English installation link inventory changed")
    for key, url in zip(keys, urls):
        token = "{{link:" + key + "}}"
        require(translated.count(token) == 1, f"Spanish installation link is missing/multiple: {key}")
        translated = translated.replace(token, url)
    versions = re.findall(r" — (Alpha\.\d+),", english)
    require(len(versions) == 4, "English direct-download version inventory changed")
    for key, version in zip(("android", "linux", "windows", "apple"), versions):
        translated = translated.replace("{{version:" + key + "}}", version)
    commands = re.findall(r"`(sudo apt install \./[^\x60]+)`", english)
    require(len(commands) == 1, "English Linux package install command changed")
    translated = translated.replace("{{linux-command}}", commands[0])
    verify_install_sections(english, translated, require)
    return translated


def verify_install_sections(english, translated, require):
    """Check downloads, displayed versions and commands under the matching H2."""
    def sections(text):
        headings = [match for match in HEADINGS.finditer(text) if match[1] == "##"]
        return [
            (heading[2], text[heading.end():headings[index + 1].start()
                              if index + 1 < len(headings) else len(text)])
            for index, heading in enumerate(headings)
        ]

    def contract(body):
        return (
            Counter(match[2] for match in LINK.finditer(body)),
            Counter(re.findall(r"\bAlpha\.\d+\b", body)),
            Counter(re.findall(r"`(sudo apt install \./[^\x60]+)`", body)),
        )

    original, localized = sections(english), sections(translated)
    require(len(original) == len(localized), "Localized installation section count changed")
    for (label, source), (_, target) in zip(original, localized):
        require(contract(source) == contract(target),
                f"Localized installation links, version or command changed under {label}")


def nav(route, labels, h, *, listening_guide=False, contribution_guide=False, privacy_guide=False):
    def msg(key, english):
        from preview_es_learn import require

        source, localized = labels[key]
        require(source == english and isinstance(localized, str) and localized.strip(),
                f"Spanish navigation source changed: {key}")
        return h(localized)

    rows = (
        ("start", "nav.start", "Start Here"), ("learn", "nav.learn", "Learn"),
        ("how-it-works", "nav.how-it-works", "How OCF works"),
        ("native-apps", "nav.native-apps", "Install OCF apps"),
    )
    if listening_guide:
        rows += (("listening", "nav.listening", "Listening Guide"),)
    if contribution_guide:
        rows += (("get-involved", "nav.get-involved", "Get involved"),)
    if privacy_guide:
        rows += (("privacy", "footer.android-privacy", "Android app privacy policy"),)
    active = "learn" if route.startswith("learn/") else route
    links = []
    for target, key, en in rows:
        href = posixpath.relpath(target, route) + "/"
        selected = ' aria-current="page"' if target == active else ""
        links.append(f'<li><a href="{href}"{selected}>{msg(key, en)}</a></li>')
    # These five known platform names are not translatable.
    names = (("android", "Android"), ("ios", "iPhone y iPad"),
             ("linux", "Linux"), ("macos", "macOS"), ("windows", "Windows"))
    for os, title in names:
        target = "listening/" + os
        href = posixpath.relpath(target, route) + "/"
        selected = ' aria-current="page"' if target == active else ""
        links.append(f'<li><a href="{href}"{selected}>{title}</a></li>')
    return (f'<a href="#main">{msg("shell.skip-link", "Skip to content")}</a>'
            f'<nav aria-label="{msg("nav.aria-label", "Main navigation")}"><ul>'
            + "".join(links) + "</ul></nav>")
