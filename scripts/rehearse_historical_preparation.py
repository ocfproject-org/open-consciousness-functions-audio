"""Local-only combined historical cue and Preparation section rehearsal.

Both existing independently pinned composers run before this join. No Pages
producer, publication configuration, network fetch or deploy action is involved.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import tempfile

import historical_reading_ui_admission as historical
import preparation_sections_after_installers as preparation
from rehearse_pt_br_official_rollout import fingerprint, inventory

HISTORY_PATHS = historical.PATHS
PREPARATION_PATHS = preparation.PREPARATION_PATHS


def combined_inventory(baseline, history, prep):
    if HISTORY_PATHS & PREPARATION_PATHS:
        raise ValueError("Historical and Preparation scopes are not disjoint")
    if not (HISTORY_PATHS | set(preparation.ROUTES)) <= baseline.keys():
        raise ValueError("Missing admitted historical or Preparation route")
    if preparation.ADDED in baseline:
        raise ValueError("Preparation scoped runtime already exists")
    # A deletion is also a changed path, so the exact delta alone cannot
    # distinguish replacing an admitted file from removing it.
    missing_history = HISTORY_PATHS - history.keys()
    if missing_history:
        raise ValueError("Missing historical overlay path: " + ", ".join(sorted(missing_history)))
    missing_preparation = PREPARATION_PATHS - prep.keys()
    if missing_preparation:
        raise ValueError("Missing Preparation overlay path: " + ", ".join(sorted(missing_preparation)))
    if preparation.changed_paths(baseline, history) != HISTORY_PATHS:
        raise ValueError("Unexpected historical overlay delta")
    preparation.verify_preparation_delta(baseline, prep)
    return (baseline | {path: history[path] for path in HISTORY_PATHS}
            | {path: prep[path] for path in PREPARATION_PATHS})


def join_outputs(baseline, history, prep, out, expected_output=None):
    if out.exists() or any(out.is_relative_to(root) for root in (baseline, history, prep)):
        raise ValueError("Need a new output outside all input artifacts")
    before, h_before, p_before = (inventory(root) for root in (baseline, history, prep))
    expected = combined_inventory(before, h_before, p_before)
    result = fingerprint(expected)
    if expected_output is not None and expected_output != result:
        raise ValueError("Combined output does not match independently measured receipt")
    try:
        # Independent normal copies: no shared writable hard links into the
        # actual deployed artifact or either independently reviewed candidate.
        shutil.copytree(baseline, out)
        for source, paths in ((history, HISTORY_PATHS), (prep, PREPARATION_PATHS)):
            for name in paths:
                shutil.copy2(source / name, out / name)
        if inventory(out) != expected or any(inventory(root) != prior for root, prior in (
                (baseline, before), (history, h_before), (prep, p_before))):
            raise ValueError("Combined artifact or one of its inputs changed unexpectedly")
    except BaseException:
        if out.exists():
            shutil.rmtree(out)
        raise
    return {
        "combined_output_tree_sha256": result,
        "changed_paths": sorted(HISTORY_PATHS | PREPARATION_PATHS),
        "unchanged_existing_files": len(before) - len(HISTORY_PATHS | set(preparation.ROUTES)),
    }


def rehearse(plan, practice, installers, stage, audio, out, label, pins=None):
    roots = (practice, installers, stage, audio)
    if (out.exists() or not out.parent.is_dir() or
            any(out.is_relative_to(root) for root in roots)):
        raise ValueError("Need a new output sibling outside all source and artifact inputs")
    if pins is not None and (set(pins) != {"historical", "preparation", "combined"} or
            not all(re.fullmatch(r"[0-9a-f]{64}", value) for value in pins.values())):
        raise ValueError("Replay requires three exact independently measured SHA-256 digests")
    before, installer_before = inventory(practice), inventory(installers)
    preparation.verify_installer_pair(before, installer_before, label)
    with tempfile.TemporaryDirectory(prefix="ocf-combined-locale-", dir=out.parent) as scratch:
        history_out = Path(scratch) / "history"
        prep_out = Path(scratch) / "preparation"
        history_proof = historical.compose(
            installers, stage, audio, history_out, preparation.INSTALLERS[label],
            None if pins is None else pins["historical"])
        prep_proof = preparation.rehearse(
            plan, practice, installers, stage, prep_out, label,
            None if pins is None else pins["preparation"])
        combined = join_outputs(installers, history_out, prep_out, out,
                                None if pins is None else pins["combined"])
        if inventory(practice) != before or inventory(installers) != installer_before:
            shutil.rmtree(out)
            raise ValueError("A combined rehearsal input changed")
    return {
        "mode": "local-only-combined-locale-no-deploy",
        "productionAuthorized": False,
        "browserVerified": False,
        "independently_pinned_output": pins is not None,
        "installer_receipt": label,
        "baseline_tree_sha256": preparation.INSTALLERS[label],
        "historical_output_tree_sha256": history_proof["output_tree_sha256"],
        "preparation_output_tree_sha256": prep_proof["output_tree_sha256"],
        **combined,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("plan", "practice", "installers", "stage", "audio", "out"):
        parser.add_argument(item, type=lambda value: Path(value).resolve())
    parser.add_argument("--installer-receipt", required=True, choices=preparation.INSTALLERS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--measure", action="store_true")
    mode.add_argument("--historical-sha")
    parser.add_argument("--preparation-sha")
    parser.add_argument("--combined-sha")
    args = parser.parse_args()
    if args.measure and (args.preparation_sha or args.combined_sha):
        parser.error("Measurement takes no output fingerprints")
    if not args.measure and not (args.preparation_sha and args.combined_sha):
        parser.error("Replay requires --historical-sha, --preparation-sha and --combined-sha")
    pins = None if args.measure else {
        "historical": args.historical_sha,
        "preparation": args.preparation_sha,
        "combined": args.combined_sha,
    }
    print(json.dumps(rehearse(args.plan, args.practice, args.installers, args.stage,
        args.audio, args.out, args.installer_receipt, pins), sort_keys=True))
