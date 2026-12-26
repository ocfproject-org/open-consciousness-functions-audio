"""Non-deploying Apple support navigation overlay on the exact four-locale Pages base.

The review JSON must remain held. The output contains only eight small changed/
added HTML files, not a deployable site or copied media. It never writes the
source checkout, baseline, workflow, or production locale registry.
"""
import argparse
from hashlib import sha256
import html
import json
from pathlib import Path

from build_apple_store_pages_review import PREFIX, ROOT, SOURCE, build, route
from preparation_sections_admission import inventory, fingerprint

BASELINE = "806976c1a703d97023eb4d34ac4b1674f594b3baacf01dbe64174900d61515e6"
BASELINE_FILES = 1274
BASELINE_SOURCE = "66d7ff3857fcd50f061da67096a48ba30dc2ca70"
BASELINE_SITE_RELEASE = "0.1.0-alpha.288"
ANCHOR = b"</article>"
NAV_ID = b'id="apple-support-review"'


def install_path(locale):
    return (Path(PREFIX[locale]) if PREFIX[locale] else Path()) / "native-apps/index.html"


def support_link(source, title):
    if source.count(ANCHOR) != 1 or NAV_ID in source:
        raise ValueError("Native apps page shape changed or already contains review navigation")
    markup = (f'<section id="apple-support-review" aria-labelledby="apple-support-heading">'
              f'<h2 id="apple-support-heading">{html.escape(title)}</h2>'
              f'<p><a href="../apple-support/index.html">{html.escape(title)}</a></p>'
              '</section>').encode("utf-8")
    return source.replace(ANCHOR, markup + ANCHOR, 1)


def compose(baseline, output):
    baseline, output = Path(baseline).resolve(), Path(output).resolve()
    if output.exists() or output.is_relative_to(ROOT) or output.is_relative_to(baseline):
        raise ValueError("Use a fresh private output directory outside source and baseline")
    before = inventory(baseline)
    if len(before) != BASELINE_FILES or fingerprint(before) != BASELINE:
        raise ValueError("Wrong exact Alpha.288 four-locale Pages tree")
    raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    if raw["status"] != "REVIEW_ONLY_NOT_PUBLISHED" or set(raw["locales"]) != set(PREFIX):
        raise ValueError("Review hold or locale set changed")
    # No existing policy, legal URL, routes, media, or other locale changes.
    # Even the reviewed Apple privacy body is withheld in this support-only mode.
    for locale in PREFIX:
        for kind in ("privacy", "support"):
            if route(locale, kind).as_posix() in before:
                raise ValueError("Unexpected pre-existing Apple support/privacy route")
    build(output, support_only=True)
    changed = {}
    for locale, fields in raw["locales"].items():
        name = install_path(locale)
        dest = output / name
        dest.parent.mkdir(parents=True, exist_ok=False)
        content = support_link((baseline / name).read_bytes(), fields["supportTitle"])
        dest.write_bytes(content)
        changed[name.as_posix()] = sha256(content).hexdigest()
    overlay = inventory(output)
    additions = {route(locale, "support").as_posix() for locale in PREFIX}
    if set(overlay) != set(changed) | additions or any(overlay[k] != v for k, v in changed.items()):
        raise ValueError("Unexpected output scope")
    if inventory(baseline) != before:
        raise ValueError("Source baseline mutated")
    return {
        "status": "SUPPORT_ONLY_REVIEW_NOT_DEPLOYABLE",
        "production_authorized": False,
        "privacy_adopted": False,
        "website_source_baseline": BASELINE_SOURCE,
        "website_release_baseline": BASELINE_SITE_RELEASE,
        "baseline_tree_sha256": BASELINE,
        "baseline_files": BASELINE_FILES,
        "review_copy_sha256": sha256(SOURCE.read_bytes()).hexdigest(),
        "unchanged_base_files": BASELINE_FILES - len(changed),
        "modified_existing_files": changed,
        "added_review_pages": {name: overlay[name] for name in sorted(additions)},
        "overlay_files": len(overlay),
        "overlay_tree_sha256": fingerprint(overlay),
        "virtual_combined_review_files": len(before | overlay),
        "virtual_combined_review_sha256": fingerprint(before | overlay),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    print(json.dumps(compose(args.baseline, args.output), sort_keys=True, indent=2))
