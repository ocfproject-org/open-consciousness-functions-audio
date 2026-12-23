"""Review-only shared localized Preferences/backup correction; no publication."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess

from rehearse_practice_interactions import patch, exact_digest
from rehearse_pt_br_official_rollout import fingerprint, inventory
from rehearse_website_locale_rollout import copy_without_alias, normalized

STAGE = "46c2027d99de5bb18dc24c6bba467e7e88ae00df"
PARENT = "9f8b49b5f4956c7c29074784d00100f50dbc7719"
PLAN = "tools/locales/shared-preferences-runtime.json"
TOOL = "tools/render-shared-preferences-runtime.py"
ASSETS = {
    "es/practice-assets/js/preferences-backup-es.js",
    "pt-br/practice-assets/js/preferences-backup-pt-br.js",
    "es/practice-assets/js/learned-es.js", "pt-br/assets/learned-ui.js",
    "es/assets/ui/editions.js", "pt-br/assets/download-editions.js",
    "pt-br/assets/docs.js", "pt-br/assets/listening-docs.js",
}
STEREO = "es/listening/stereo-check/index.html"


def git(source, *args):
    return subprocess.check_output(["git", "-C", source, *args])


def route_inventory(files):
    return {name for name in files
            if name.startswith(("es/", "pt-br/")) and name.endswith("/index.html")}


def validate_plan(plan):
    assets, routes = plan["assets"], plan["routes"]
    if plan.get("schema") != 1 or plan.get("base") != PARENT or set(assets) != ASSETS:
        raise ValueError("Unexpected reviewed localized runtime inventory")
    if (len(routes) != 179 or len([name for name in routes if name.startswith("es/")]) != 89
            or len([name for name in routes if name.startswith("pt-br/")]) != 90
            or route_inventory(routes) != set(routes) or STEREO in routes):
        raise ValueError("Unexpected shared Preferences route inventory")
    for name, edits in routes.items():
        locale = name.split("/")[0]
        target = f'src="/ocf-website-staging/{locale}/practice-assets/js/preferences-backup-{locale}.js?v=locale-backup-2"'
        if sum(edit["after"] == target for edit in edits) != 1:
            raise ValueError(f"Locale backup route missing its exact binding: {name}")
        for edit in edits:
            if (edit["count"] != 1 or not re.fullmatch(r'src="[^"]+"', edit["before"])
                    or not re.fullmatch(rf'src="/ocf-website-staging/{locale}/[^"]+\?v=locale-backup-2"', edit["after"])):
                raise ValueError(f"Unexpected route slot edit: {name}")
    return assets, routes


def compose(baseline, stage, output, expected_baseline, expected_output=None):
    if output.exists() or output.is_relative_to(baseline) or output.is_relative_to(stage):
        raise ValueError("Output must be new and outside both inputs")
    if (git(stage, "rev-parse", "HEAD").decode().strip() != STAGE
            or git(stage, "rev-parse", "HEAD^").decode().strip() != PARENT
            or git(stage, "status", "--porcelain")):
        raise ValueError("Need exact clean reviewed staging source and parent")
    plan = json.loads(git(stage, "show", f"HEAD:{PLAN}"))
    assets, routes = validate_plan(plan)
    edits = assets | routes
    if set(git(stage, "diff", "--name-only", "HEAD^", "HEAD").decode().splitlines()) != set(edits) | {PLAN, TOOL}:
        raise ValueError("Unexpected source path inventory")
    before = inventory(baseline)
    if fingerprint(before) != exact_digest(expected_baseline):
        raise ValueError("Baseline differs from independently verified artifact")
    if route_inventory(before) != set(routes) | {STEREO}:
        raise ValueError("Baseline localized route inventory differs from reviewed source")
    updates = {}
    for name, corrections in edits.items():
        previous = git(stage, "show", f"HEAD^:{name}")
        current = git(stage, "show", f"HEAD:{name}")
        if patch(previous, corrections) != current:
            raise ValueError(f"Source correction does not replay: {name}")
        if name not in before:
            raise ValueError(f"Missing admitted path: {name}")
        corrected = patch((baseline / name).read_bytes(), corrections, official=True)
        if name in assets and corrected != normalized(current):
            raise ValueError(f"Official runtime differs from reviewed source: {name}")
        if b"/ocf-website-staging/" in corrected:
            raise ValueError(f"Staging mount leaked: {name}")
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
            raise ValueError("Replayed output differs from independently reviewed output")
    except BaseException:
        if output.exists():
            shutil.rmtree(output)
        raise
    return {"mode": "review-only-no-deploy", "stage_commit": STAGE,
            "baseline_sha256": expected_baseline, "output_sha256": actual,
            "localized_routes": len(routes), "localized_runtime_assets": sorted(assets),
            "unchanged_files": len(before) - len(updates),
            "production_authorized": False, "browser_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("baseline", "stage", "output"):
        parser.add_argument(key, type=lambda value: Path(value).resolve())
    parser.add_argument("--baseline-sha", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--measure", action="store_true")
    mode.add_argument("--output-sha")
    args = parser.parse_args()
    print(json.dumps(compose(args.baseline, args.stage, args.output,
                             args.baseline_sha, args.output_sha), sort_keys=True))


if __name__ == "__main__":
    main()
