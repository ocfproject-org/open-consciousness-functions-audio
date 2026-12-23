"""Local-only admission rehearsal for the historical My Morning reading overlay."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from rehearse_pt_br_official_rollout import fingerprint, inventory
from rehearse_website_locale_rollout import copy_without_alias, normalized

STAGING_BASE = "9f8b49b5f4956c7c29074784d00100f50dbc7719"
STAGING_TOOL = "b8e5bf6b3576f408b2ef78a32e0e9618c5ab2cfa"
HISTORICAL = "5ff8ad42432fc34e6e66a46e217310b8638b7843"
HISTORICAL_BASELINES = {
    # Practice UI before and after the separately reviewed installer-only overlay.
    "e462d67cacc68a674215fb64dbb48a4a1e597384dcd6c1ec1ab5069f15e5dcb9",
    "186af570b5cbb039361fa050fd627d9001fe4489123a04e03b663c43ee0ff618",
    "4438db00181aa607d06d250b3aca815f511830b326ab7c30771c09f20268a1f0",
}
TOOL_PATH = "tools/historical-morning-reading-overlay.mjs"
PACK_PATH = "docs/localization/historical-human-plus-cues.json"
ORIGINAL_PATH = "scripts/morning_originals.json"
PACK_BLOB = "27f81235a73649e7430287ab0e4054d4399922f6"
ORIGINAL_BLOB = "fe0d99859c3e6a43e4fee85a28d7ef2e4ad2eac5"
LOCALES = ("es", "pt-br")


def file_set(locale):
    return (
        f"{locale}/my-morning/index.html",
        f"{locale}/practice-assets/js/morning-{locale}.js",
    )


PATHS = {path for locale in LOCALES for path in file_set(locale)}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def blob(repo, ref, path):
    return git(repo, "show", f"{ref}:{path}")


def digest(data):
    return sha256(data).hexdigest()


def asset_slot(html, locale):
    filename = f"morning-{locale}.js".encode()
    pattern = rb'<script\b[^>]+src="([^"]*/' + re.escape(filename) + rb')\?v=([A-Za-z0-9_-]+)"[^>]*></script>'
    matches = list(re.finditer(pattern, html))
    if len(matches) != 1:
        raise ValueError("Missing exact localized Morning script slot")
    return matches[0]


def patch_page(baseline, source_before, source_after, locale):
    old = asset_slot(source_before, locale)
    new = asset_slot(source_after, locale)
    actual = asset_slot(baseline, locale)
    if (
        new[2] != b"historical-reading-1"
        or source_before[: old.start(2)] + new[2] + source_before[old.end(2) :] != source_after
        or actual[0] != old[0]
    ):
        raise ValueError("Localized Morning HTML differs outside the reviewed script version")
    return baseline[: actual.start(2)] + new[2] + baseline[actual.end(2) :]


def admitted_updates(baseline, stage_before, proposed):
    if set(stage_before) != PATHS or set(proposed) != PATHS:
        raise ValueError("Unexpected localized Morning overlay paths")
    updates = {}
    for locale in LOCALES:
        html, runtime = file_set(locale)
        old_script = normalized(stage_before[runtime])
        new_script = normalized(proposed[runtime])
        if (baseline / runtime).read_bytes() != old_script or old_script == new_script:
            raise ValueError("Existing localized Morning runtime differs from pinned practice UI")
        updates[html] = patch_page(
            (baseline / html).read_bytes(),
            normalized(stage_before[html]),
            normalized(proposed[html]),
            locale,
        )
        updates[runtime] = new_script
    return updates


def build_projection(website, audio, workspace):
    if git(website, "rev-parse", f"{STAGING_TOOL}^").decode().strip() != STAGING_BASE:
        raise ValueError("Unexpected Staging source ancestry")
    for path, expected in ((PACK_PATH, PACK_BLOB), (ORIGINAL_PATH, ORIGINAL_BLOB)):
        if git(audio, "rev-parse", f"{HISTORICAL}:{path}").decode().strip() != expected:
            raise ValueError("Unexpected historical Audio source object")
    script = workspace / "historical-morning-reading-overlay.mjs"
    script.write_bytes(blob(website, STAGING_TOOL, TOOL_PATH))
    out = workspace / "overlay"
    subprocess.run(["node", str(script), str(website), str(audio), str(out)], check=True)
    packed = inventory(out)
    if set(packed) != PATHS:
        raise ValueError("Unexpected generated output tree")
    return {path: (out / path).read_bytes() for path in sorted(PATHS)}


def compose(baseline, website, audio, out, expected_baseline, expected_output):
    if out.exists() or out.is_relative_to(baseline) or out.is_relative_to(website) or out.is_relative_to(audio):
        raise ValueError("Need a new artifact path outside all input directories")
    any_baseline = inventory(baseline)
    if expected_baseline not in HISTORICAL_BASELINES or fingerprint(any_baseline) != expected_baseline:
        raise ValueError("Unexpected admitted practice UI baseline")
    original = {path: blob(website, STAGING_BASE, path) for path in sorted(PATHS)}
    with tempfile.TemporaryDirectory(prefix="ocf-historical-ui-") as directory:
        proposed = build_projection(website, audio, Path(directory))
    updates = admitted_updates(baseline, original, proposed)
    expected = any_baseline | {path: digest(body) for path, body in updates.items()}
    after = fingerprint(expected)
    if expected_output is not None and expected_output != after:
        raise ValueError("Output does not match independently measured receipt")
    if any(any_baseline[path] == expected[path] for path in PATHS):
        raise ValueError("Expected all four localized paths to change")
    try:
        shutil.copytree(baseline, out, copy_function=copy_without_alias)
        for path, body in updates.items():
            target = out / path
            target.unlink()
            target.write_bytes(body)
        if inventory(out) != expected or inventory(baseline) != any_baseline:
            raise ValueError("Unexpected change to historical overlay input or output")
    except BaseException:
        if out.exists():
            shutil.rmtree(out)
        raise
    return {
        "mode": "local-only-no-deploy",
        "productionAuthorized": False,
        "staging_source": STAGING_TOOL,
        "historical_source": HISTORICAL,
        "historical_pack_blob": PACK_BLOB,
        "canonical_original_blob": ORIGINAL_BLOB,
        "baseline_tree_sha256": expected_baseline,
        "output_tree_sha256": after,
        "independently_pinned_output": expected_output is not None,
        "unchanged_files": len(any_baseline) - len(updates),
        "changed_paths": {
            path: {"old": any_baseline[path], "new": expected[path]} for path in sorted(PATHS)
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("baseline", "website", "audio", "out"):
        parser.add_argument(key, type=lambda path: Path(path).resolve())
    parser.add_argument("--baseline-sha", required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--measure", action="store_true")
    modes.add_argument("--output-sha")
    args = parser.parse_args()
    print(json.dumps(compose(
        args.baseline, args.website, args.audio, args.out, args.baseline_sha, args.output_sha
    ), sort_keys=True))


if __name__ == "__main__":
    main()
