"""Stage contribution and feedback guidance without contacting services."""
from collections import Counter
import hashlib
from urllib.parse import urljoin, urlsplit

from build_public_site import _feedback_contact, _slug, render_markdown
from es_onboarding_preview import HEADINGS, LINK, PUBLIC
from knowledge_base import h


ROUTE = "get-involved"
START = "  // Construct the address only on request;"
END = "  // Local, short stereo signal only:"
HIDE_FALLBACK = "  document.querySelectorAll('[data-no-script-note]').forEach(note => { note.hidden = true; });"


def compile_contribution(root, drafts, *, onboarding, portuguese=False):
    from preview_es_learn import read, require

    locale = "pt-BR" if portuguese else "Spanish"
    receipt = read(drafts / "contribution-source.json")
    english = (root / "docs/website/get-involved.md").read_text(encoding="utf-8")
    translated = (drafts / "get-involved.md").read_text(encoding="utf-8")
    markup = _feedback_contact()
    docs = (root / "site/assets/js/docs.js").read_text(encoding="utf-8")
    require(docs.count(START) == docs.count(END) == docs.count(HIDE_FALLBACK) == 1,
            "English feedback client boundaries changed")
    reveal = docs[docs.index(START):docs.index(END)]
    for name, text in (("article", english), ("feedback", markup), ("client", reveal)):
        require(hashlib.sha256(text.encode("utf-8")).hexdigest() == receipt["sha256"][name],
                f"English contribution source changed: {name}")
    hrefs = lambda text: Counter(match[2] for match in LINK.finditer(text))
    require(hrefs(english) == hrefs(translated), f"{locale} contribution destinations changed")
    src_headings, es_headings = HEADINGS.findall(english), HEADINGS.findall(translated)
    require([level for level, _ in src_headings] == [level for level, _ in es_headings],
            f"{locale} contribution section inventory changed")

    def bind_link(match):
        dest = match[2]
        if dest.startswith("#") or urlsplit(dest).scheme:
            return match[0]
        url = dest if onboarding and dest == "../native-apps/" else urljoin(PUBLIC + ROUTE + "/", dest)
        return match[1] + url + match[3]

    body = render_markdown(LINK.sub(bind_link, translated))
    for (marks, label), (_, es_label) in zip(src_headings, es_headings):
        old = f'<h{len(marks)} id="{_slug(es_label)}">'
        new = f'<h{len(marks)} id="{_slug(label)}">'
        require(body.count(old) == 1, f"{locale} contribution heading changed: {es_label}")
        body = body.replace(old, new, 1)
    strings = read(drafts / "contribution-messages.json")["messages"]
    shared = read(drafts / "shell-messages.json")["messages"]
    english_discord, local_discord = shared["footer.community-discord"]
    invitation = "Entre no " if portuguese else "Únete al "
    strings["feedback.discord"] = ["Join the " + english_discord, invitation + local_discord]
    for key, (source, translated) in strings.items():
        # at/dot also appear as literal obfuscation in the address and note.
        # Localize the accessible labels but keep the literal fallback exact.
        if key in {"feedback.email-at", "feedback.email-dot"}:
            source, translated = (f'aria-label="{h(value)}"' for value in (source, translated))
        else:
            source, translated = h(source), h(translated)
        require(markup.count(source) == 1, f"English feedback label drifted: {key}")
        markup = markup.replace(source, translated, 1)
    script = "(() => {\n  'use strict';\n" + HIDE_FALLBACK + "\n" + reveal + "})();\n"
    return es_headings[0][1], body + markup, script
