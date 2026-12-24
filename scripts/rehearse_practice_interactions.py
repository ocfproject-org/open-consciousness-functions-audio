"""Measure or replay a review-only localized practice interaction correction.

No network, deployment, producer configuration, or workflow switch. Exact
source and whole artifact fingerprints are mandatory.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess

from rehearse_pt_br_official_rollout import fingerprint, inventory
from rehearse_website_locale_rollout import copy_without_alias, normalized

STAGE = "42228aaf19048d2cd00eea493b55b43452612d96"
PARENT = "9f8b49b5f4956c7c29074784d00100f50dbc7719"
PLAN = "tools/locales/affirmation-interactions.json"
TOOL = "tools/render-localized-affirmation-interactions.py"
LOCALES = ("es", "pt-br")
PATHS = {
    f"{locale}/{view}/index.html"
    for locale in LOCALES for view in ("affirmations", "my-morning")
} | {
    f"{locale}/practice-assets/js/affirmations-{locale}.js"
    for locale in LOCALES
}


def git(source, *args):
    return subprocess.check_output(["git", "-C", source, *args])


def exact_digest(value):
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("Expected independently verified artifact SHA-256")
    return value


def patch(data, edits, *, official=False):
    for item in edits:
        before = item["before"].encode()
        after = item["after"].encode()
        if official:
            before, after = normalized(before), normalized(after)
        count = item["count"]
        if not before or not after or type(count) is not int or count < 1:
            raise ValueError("Invalid reviewed correction")
        if data.count(before) != count:
            raise ValueError("Existing localized practice slot does not match the reviewed source")
        data = data.replace(before, after)
    return data


def compose(baseline, stage, output, expected_baseline, expected_output=None):
    if (output.exists() or output.is_relative_to(baseline) or
            output.is_relative_to(stage)):
        raise ValueError("Output must be new and outside both inputs")
    if (git(stage, "rev-parse", "HEAD").decode().strip() != STAGE or
            git(stage, "rev-parse", "HEAD^").decode().strip() != PARENT or
            git(stage, "status", "--porcelain")):
        raise ValueError("Need the exact clean reviewed staging commit and its parent")
    paths = set(git(stage, "diff", "--name-only", "HEAD^", "HEAD").decode().splitlines())
    if paths != PATHS | {PLAN, TOOL}:
        raise ValueError("Unexpected staged path inventory")
    plan = json.loads(git(stage, "show", f"HEAD:{PLAN}"))
    if plan.get("schema") != 1 or plan.get("base") != PARENT or set(plan["files"]) != PATHS:
        raise ValueError("Unexpected correction manifest")
    before = inventory(baseline)
    if fingerprint(before) != exact_digest(expected_baseline):
        raise ValueError("Baseline differs from its independently measured artifact")
    updates = {}
    for name, edits in plan["files"].items():
        previous = git(stage, "show", f"HEAD^:{name}")
        current = git(stage, "show", f"HEAD:{name}")
        if patch(previous, edits) != current:
            raise ValueError(f"Stage correction does not replay byte-for-byte: {name}")
        if name not in before:
            raise ValueError(f"Missing admitted root path: {name}")
        official = (baseline / name).read_bytes()
        corrected = patch(official, edits, official=True)
        if name.endswith(".js") and corrected != normalized(current):
            raise ValueError(f"Official reader differs from reviewed runtime: {name}")
        if b"/ocf-website-staging/" in corrected:
            raise ValueError(f"Staging mount leaked into {name}")
        updates[name] = corrected
    try:
        shutil.copytree(baseline, output, copy_function=copy_without_alias)
        for name, value in updates.items():
            path = output / name
            path.unlink()
            path.write_bytes(value)
        expected = before | {name: sha256(value).hexdigest() for name, value in updates.items()}
        if inventory(baseline) != before or inventory(output) != expected:
            raise ValueError("Unexpected changed artifact bytes")
        actual = fingerprint(expected)
        if expected_output is not None and actual != exact_digest(expected_output):
            raise ValueError("Replayed output differs from the independently verified artifact")
    except BaseException:
        if output.exists():
            shutil.rmtree(output)
        raise
    return {"mode": "review-only-no-deploy", "stage_commit": STAGE,
            "baseline_sha256": expected_baseline, "output_sha256": actual,
            "localized_paths": sorted(updates), "unchanged_files": len(before) - len(updates),
            "production_authorized": False, "browser_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("baseline", "stage", "output"):
        parser.add_argument(item, type=lambda name: Path(name).resolve())
    parser.add_argument("--baseline-sha", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--measure", action="store_true")
    mode.add_argument("--output-sha")
    args = parser.parse_args()
    print(json.dumps(compose(args.baseline, args.stage, args.output,
                              args.baseline_sha, args.output_sha), sort_keys=True))


if __name__ == "__main__":
    main()
