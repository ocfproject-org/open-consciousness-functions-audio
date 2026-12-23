"""Nondeploying rehearsal of Preparation mapping after exact installer overlays."""
import argparse
import json
from pathlib import Path

from preparation_sections_admission import ADDED, ROUTES, compose, fingerprint, inventory, read_plan

PRACTICE = "e462d67cacc68a674215fb64dbb48a4a1e597384dcd6c1ec1ab5069f15e5dcb9"
INSTALLERS = {
    "alpha.247-mixed": "186af570b5cbb039361fa050fd627d9001fe4489123a04e03b663c43ee0ff618",
    "alpha.248-mixed": "4438db00181aa607d06d250b3aca815f511830b326ab7c30771c09f20268a1f0",
}
INSTALLER_PATHS = {
    "native-apps/index.html", "es/native-apps/index.html", "pt-br/native-apps/index.html",
}
PREPARATION_PATHS = set(ROUTES) | {ADDED}


def changed_paths(before, after):
    return {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}


def verify_installer_pair(practice, installers, label):
    if fingerprint(practice) != PRACTICE or fingerprint(installers) != INSTALLERS.get(label):
        raise ValueError("Unexpected exact practice or installer artifact fingerprint")
    if changed_paths(practice, installers) != INSTALLER_PATHS:
        raise ValueError("Installer artifact differs outside exactly its three routes")


def verify_preparation_delta(before, after):
    if changed_paths(before, after) != PREPARATION_PATHS or ADDED in before:
        raise ValueError("Unexpected post-installer Preparation delta")
    if any(path not in before or path not in after for path in ROUTES) or ADDED not in after:
        raise ValueError("Missing Preparation route or its scoped runtime")


def rehearse(plan_path, practice, installers, stage, out, label, output_sha):
    if out.exists() or any(out.is_relative_to(root) for root in (practice, installers, stage)):
        raise ValueError("Need a fresh artifact directory outside each input")
    plan = read_plan(plan_path)
    if plan["enabled"] or plan["baseline_tree_sha256"] != PRACTICE:
        raise ValueError("Expected disabled #128 plan on the exact practice baseline")
    practice_before, installer_before = inventory(practice), inventory(installers)
    verify_installer_pair(practice_before, installer_before, label)
    scoped = {**plan, "baseline_tree_sha256": INSTALLERS[label]}
    if output_sha is not None:
        scoped["output_tree_sha256"] = output_sha
    result = compose(scoped, installers, stage, out, measure=output_sha is None)
    candidate = inventory(out)
    verify_preparation_delta(installer_before, candidate)
    if inventory(practice) != practice_before or inventory(installers) != installer_before:
        raise ValueError("Rehearsal changed an input")
    return {
        "productionAuthorized": False,
        "mode": "nondeploying-preparation-after-installers",
        "practice_tree": PRACTICE,
        "installer_tree": INSTALLERS[label],
        "installer_links_byte_identical": True,
        "independent_output_pin": output_sha is not None,
        **result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("plan", "practice", "installers", "stage", "out"):
        parser.add_argument(key, type=lambda path: Path(path).resolve())
    parser.add_argument("--installer-receipt", choices=INSTALLERS, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--measure", action="store_true")
    mode.add_argument("--output-sha")
    args = parser.parse_args()
    print(json.dumps(rehearse(
        args.plan, args.practice, args.installers, args.stage, args.out,
        args.installer_receipt, args.output_sha,
    ), sort_keys=True))
