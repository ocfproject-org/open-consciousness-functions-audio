"""Complete static Listening Guide support for the private Spanish preview."""
import hashlib
import posixpath
from urllib.parse import urljoin, urlsplit

from build_public_site import _device_links, _recommended_settings, _slug, render_markdown
from es_onboarding_preview import HEADINGS, LINK, PUBLIC
from knowledge_base import h


ROUTE = "listening"
LEGACY_ANCHORS = {
    "listening-guide": "welcome-to-ocf",
    "project-overview": "what-ocf-is",
    "before-listening": "a-comfortable-environment",
}


def compile_listening(root, drafts, guide_routes, *, portuguese=False):
    from preview_es_learn import read, require

    source_receipt = (root / "docs/localization/drafts/es/listening-source.json"
                      if portuguese else drafts / "listening-source.json")
    info = read(source_receipt)
    pin = read(root / "site/source.json")["source_commit"]
    require(pin == info["core_pin"], "pinned Core Listening Guide changed")
    smart = (root / "docs/website/smart-play.md").read_text(encoding="utf-8")
    additions = _recommended_settings(pin) + _device_links()
    for source, receipt_key in [(smart, "audio_smart_help_sha256"),
                                (additions, "audio_generated_settings_sha256")]:
        require(hashlib.sha256(source.encode("utf-8")).hexdigest() == info[receipt_key],
                f"English Listening Guide supplement changed: {receipt_key}")
    routes = set(guide_routes) | {"listening/stereo-check"}
    if not portuguese:
        routes.update({"learn", "learn/glossary", "learn/faq"})

    def link(match):
        target = match[2]
        if target.startswith("#") or urlsplit(target).scheme:
            return match[0]
        absolute = urljoin(PUBLIC + ROUTE + "/", target)
        parsed = urlsplit(absolute)
        route = parsed.path.strip("/")
        if parsed.netloc == "ocfproject.org" and route in routes:
            relative = posixpath.relpath(route, ROUTE) + "/"
            if parsed.fragment:
                relative += "#" + parsed.fragment
            return match[1] + relative + match[3]
        return match[1] + absolute + match[3]

    def render_source(doc):
        article = (drafts / (doc + ".md")).read_text(encoding="utf-8")
        headings = HEADINGS.findall(article)
        identifiers = info["headings"][doc]
        require([len(level) for level, _ in headings] == [level for level, _ in identifiers],
                f"Spanish Listening Guide section inventory changed: {doc}")
        sections = []
        for (level, title), (_, ident) in zip(headings, identifiers):
            href = f"#{ident}"
            sections.append((len(level), ident, title, href))
        markup = render_markdown(LINK.sub(link, article))
        for level, ident, title, href in sections:
            found = f'<h{level} id="{_slug(title)}">{h(title)}</h{level}>'
            incoming = (f'<span id="{LEGACY_ANCHORS[ident]}"></span>'
                        if ident in LEGACY_ANCHORS else "")
            require(markup.count(found) == 1, f"Spanish Listening Guide heading changed: {ident}")
            markup = markup.replace(found, incoming + f'<h{level} id="{ident}"><a href="{href}">{h(title)}</a></h{level}>', 1)
        return markup, sections

    article, headings = render_source("listening-guide")
    smart, smart_headings = render_source("smart-play")
    device, device_headings = render_source("listening-device-help")

    # Insert the complete authored help at the same anchors as the public guide.
    smart_faq = '<h2 id="common-questions">'
    smart, smart_questions = smart.split(smart_faq, 1)
    smart_questions = smart_questions.split("</h2>", 1)[1]
    faq_end = '<h2 id="function-guides">'
    guide_scope = (
        '<p id="glossary-link">Consulta el <a href="../learn/glossary/">glosario</a> '
        'y las <a href="../learn/faq/">preguntas frecuentes</a>.</p>'
        '<section id="stereo-test"><h2>Comprueba el canal izquierdo y el derecho</h2>'
        '<p><a href="stereo-check/#stereo-test">Abrir la prueba de audio estéreo</a></p></section>'
    )
    smart_scope = (
        '<p>Esta ayuda está en español. Las grabaciones, sus transcripciones y los controles '
        'de Smart Play siguen en el <a href="https://ocfproject.org/listening/#smart-play">reproductor '
        'y la guía públicos en inglés</a>. La prueba de audio estéreo de esta vista previa no reproduce sesiones.</p>'
    )
    toc_label = "En esta página"
    stereo_title = "Comprueba el canal izquierdo y el derecho"
    if portuguese:
        messages = read(drafts / "listening-preview-messages.json")["messages"]
        toc_label = read(drafts / "shell-messages.json")["messages"]["shell.on-this-page"][1]
        stereo_title = messages["stereo-title"]
        guide_scope = (
            f'<p id="glossary-link"><a href="{PUBLIC}glossary/">{h(messages["glossary"])}</a></p>'
            f'<section id="stereo-test"><h2>{h(stereo_title)}</h2>'
            f'<p><a href="stereo-check/#stereo-test">{h(messages["stereo-link"])}</a></p></section>'
        )
        smart_scope = (f'<p>{h(messages["smart-scope-before"])}'
                       f'<a href="{PUBLIC}listening/#smart-play">{h(messages["smart-scope-link"])}</a>'
                       f'{h(messages["smart-scope-after"])}</p>')
    article = article.replace("</h1>", "</h1>" + guide_scope, 1)
    title = headings[0][2]
    toc_entries = [(2, "stereo-test", stereo_title, "#stereo-test")]
    for row in headings[1:]:
        if row[1] == "editions-and-versions":
            toc_entries.extend(smart_headings[:1])
        if row[1] == "function-guides":
            toc_entries.extend(smart_headings[2:])
        toc_entries.append(row)
    toc_entries.extend(device_headings)
    toc = f'<nav aria-label="{h(toc_label)}"><ul>' + "".join(
        f'<li><a href="{target}">{h(label)}</a></li>'
        for _level, _, label, target in toc_entries
    ) + "</ul></nav>"
    article = (article.replace('<h2 id="editions-and-versions">', smart + smart_scope + '<h2 id="editions-and-versions">', 1)
               .replace(faq_end, smart_questions + faq_end, 1))
    return title, toc + article + device
