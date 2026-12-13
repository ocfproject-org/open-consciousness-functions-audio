"""Render the exact Android privacy policy counterpart inside the private stage."""
from collections import Counter
import hashlib

from build_public_site import _slug, render_markdown
from es_onboarding_preview import HEADINGS, LINK


ROUTE = "privacy"


def compile_privacy(root, drafts):
    from preview_es_learn import read, require

    receipt = read(drafts / "privacy-source.json")
    english = (root / "docs/website/privacy.md").read_text(encoding="utf-8")
    spanish = (drafts / "privacy.md").read_text(encoding="utf-8")
    require(hashlib.sha256(english.encode("utf-8")).hexdigest() == receipt["english_sha256"],
            "English Android privacy source changed; reconcile the Spanish text")
    require(hashlib.sha256(spanish.encode("utf-8")).hexdigest() == receipt["spanish_sha256"],
            "Spanish Android privacy translation changed; reconcile the source receipt")
    hrefs = lambda text: Counter(link[2] for link in LINK.finditer(text))
    require(hrefs(english) == hrefs(spanish) == {"mailto:ocf-app@ocfproject.org": 1},
            "Android privacy contact or link inventory changed")
    original, localized = HEADINGS.findall(english), HEADINGS.findall(spanish)
    require([marks for marks, _ in original] == [marks for marks, _ in localized],
            "Spanish Android privacy section inventory changed")
    # Keep the existing production presentation: the general renderer does
    # not turn Markdown mailto destinations into automatic links.
    page = render_markdown(spanish)
    for (marks, source), (_, translated) in zip(original, localized):
        old = f'<h{len(marks)} id="{_slug(translated)}">'
        new = f'<h{len(marks)} id="{_slug(source)}">'
        require(page.count(old) == 1, f"Spanish Android privacy heading changed: {translated}")
        page = page.replace(old, new, 1)
    return localized[0][1], page
