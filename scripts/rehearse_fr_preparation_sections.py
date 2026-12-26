"""Private French extension of the exact pre-existing Preparation section map."""
import argparse
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import shutil

from preparation_sections_admission import fields, IDs, inventory, fingerprint

PINNED = {
    "staging-language.js": "a57b73891b11dad11c1736265825cd39a4dbaeb994609a15ba454247ad8d1799",
    "locale-sections.json": "27fa078227ee8389e8660d6815cd7883cef6e05f0e02d032767bbc64b7a47283",
}
ROUTES = {"preparation-learning/index.html": "en-US",
          "es/preparation-learning/index.html": "es",
          "pt-br/preparation-learning/index.html": "pt-BR",
          "fr/preparation-learning/index.html": "fr"}
ADDED = "preparation-section-language.js"


def digest(raw):
    return sha256(raw).hexdigest()


def patch_route(raw, locale, sections):
    """Change only the reviewed locale configuration and Preparation script slot."""
    slot, config = fields(raw)
    if config["current"] != locale or "sections" in config:
        raise ValueError("Unexpected Preparation route identity")
    ids = IDs(raw).ids
    for section in sections.values():
        anchor = section["anchors"].get(locale) or section["fallbacks"][locale]
        if ids.count(anchor) != 1:
            raise ValueError(f"Missing or duplicate Preparation anchor: {locale} #{anchor}")
    config["sections"] = sections
    encoded = escape(json.dumps(config, separators=(",", ":")), quote=True).encode()
    start, end = slot.span("data")
    offset = slot.start()
    replacement = slot[0][:start-offset] + encoded + slot[0][end-offset:]
    old_runtime = b"/staging-language.js?v=1"
    if replacement.count(old_runtime) != 1:
        raise ValueError("Unexpected original route runtime")
    replacement = replacement.replace(old_runtime, f"/{ADDED}?v=1".encode(), 1)
    return raw[:slot.start()] + replacement + raw[slot.end():]


def compose(baseline, pinned, output):
    if output.exists() or output.is_relative_to(baseline):
        raise ValueError("Use a fresh private output")
    old = inventory(baseline)
    if ADDED in old:
        raise ValueError("Preparation runtime already present")
    files = {name: (pinned / name).read_bytes() for name in PINNED}
    if {name: digest(raw) for name, raw in files.items()} != PINNED:
        raise ValueError("Original #128 source bytes drifted")
    sections, = json.loads(files["locale-sections.json"]).values()
    sections["preparation.transcript"]["anchors"]["fr"] = "guion-fr"
    changes = {route: patch_route((baseline / route).read_bytes(), locale, sections)
               for route, locale in ROUTES.items()}
    changes[ADDED] = files["staging-language.js"]
    shutil.copytree(baseline, output)
    for name, body in changes.items():
        (output / name).write_bytes(body)
    expected = old | {name: digest(raw) for name, raw in changes.items()}
    if inventory(output) != expected or inventory(baseline) != old:
        raise ValueError("Unexpected artifact or input change")
    print(json.dumps({"scope": "private, no deployment",
                      "baseline": fingerprint(old), "candidate": fingerprint(expected),
                      "changed_paths": sorted(changes)}, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "pinned", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    compose(args.baseline.resolve(), args.pinned.resolve(), args.output.resolve())
