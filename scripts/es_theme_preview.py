"""Compile the genuine site color preference independently of recording data."""
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from build_public_site import _apply_edition_presentation
from knowledge_base import h


THEME_SHA = "ab9c8b02c61ffd2e1311fc75dadf7acade108b287329203121aa1093220c56f2"
PREFERENCES_SHA = "889551f8beeb4014388ed9ca5e03d50478ba53608d27cca4adcbde01167ac46f"
START = "  const themeButton = document.querySelector('[data-theme-toggle]');"
END = "  // Static downloads remain complete without JS."
LABEL = "      const label = preference[0].toUpperCase() + preference.slice(1);"
CAPTION = "`Theme: ${label}`"
ARIA = "`Color theme: ${label}. Activate to change.`"


def compile_theme(root, drafts):
    from preview_es_learn import read, require

    docs = (root / "site/assets/js/docs.js").read_text(encoding="utf-8")
    preferences = (root / "site/assets/js/preferences.js").read_text(encoding="utf-8")
    require(docs.count(START) == docs.count(END) == 1, "English theme client boundary changed")
    block = docs[docs.index(START):docs.index(END)]
    for body, expected in ((block, THEME_SHA), (preferences, PREFERENCES_SHA)):
        require(hashlib.sha256(body.encode()).hexdigest() == expected,
                "English theme/modal source changed; reconcile preview bindings")

    registry = read(drafts / "playback-catalog-messages.json")
    runtime = registry["sources"]["site/assets/js/docs.js"]["messages"]
    labels = {}
    for mode in ("system", "light", "dark", "black"):
        source, translated = runtime["docs.theme." + mode]
        require(source == mode.title() and translated, f"Localized theme value missing/drifted: {mode}")
        labels[mode] = translated
    lookup = json.dumps(labels, ensure_ascii=False)
    require(block.count(LABEL) == 1, "English theme label generation changed")
    block = block.replace(LABEL, f"      const label = ({lookup})[preference];", 1)
    for key, original in [("label", CAPTION), ("aria", ARIA)]:
        source, translated = runtime["docs.theme." + key]
        require(original == "`" + source.replace("{label}", "${label}") + "`"
                and block.count(original) == 1 and translated.count("{label}") == 1,
                f"Localized theme status message drifted: {key}")
        before, after = translated.split("{label}")
        block = block.replace(original, json.dumps(before, ensure_ascii=False) + " + label + "
                              + json.dumps(after, ensure_ascii=False), 1)

    # Generate the actual upstream dialog, taking only the available independent preference.
    with TemporaryDirectory(prefix="ocf-theme-markup-") as tmp:
        stage = Path(tmp)
        page = stage / "index.html"
        page.write_text("<html><head></head><body></body></html>", encoding="utf-8")
        _apply_edition_presentation(stage, {"releases": []})
        rendered = page.read_text(encoding="utf-8")
    dialogs = re.findall(r'<dialog id="preferences".*?</dialog>', rendered, re.S)
    require(len(dialogs) == 1, "English preferences dialog changed")
    markup, sections = re.subn(r'<section class="edition-preference".*?</section>', '', dialogs[0], flags=re.S)
    require(sections == 1 and "<select" not in markup, "English edition preference structure changed")
    receipt = read(drafts / "theme-preferences-messages.json")["messages"]
    preferences_label = read(drafts / "shell-messages.json")["messages"]["shell.preferences"]
    substitutions = {
        preferences_label[0]: preferences_label[1],
        receipt["preferences.close"][0]: receipt["preferences.close"][1],
        "Theme: System": runtime["docs.theme.label"][1].replace("{label}", labels["system"]),
        "Color theme: System": runtime["docs.theme.aria"][1].replace("{label}", labels["system"]),
    }
    for source, translated in substitutions.items():
        require(markup.count(h(source)) == 1, f"English theme markup changed: {source}")
        markup = markup.replace(h(source), h(translated), 1)
    note = h(receipt["preferences.preview"][1])
    markup = markup.replace("</dialog>", f"<p>{note}</p></dialog>")
    trigger = f'<button class="preferences-open" type="button" data-preferences-open hidden>{h(preferences_label[1])}</button>'
    script = preferences + "\n(() => {\n  'use strict';\n" + block + "})();\n"
    return trigger, markup, script
