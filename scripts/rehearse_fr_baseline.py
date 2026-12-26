"""Reconstruct a French rehearsal installer baseline from the deployed practice proof.

The existing three-language rollback is pinned separately. A proposed installer
update is composed independently before French routing, never deployed here.
"""
import argparse
import json
from pathlib import Path
import re
import shutil

from native_apps_download_overlay import compose, read_plan


HEX = re.compile(r"[a-f0-9]{64}")


def verify_plan(plan, practice_proof, rollback_proof, installer_plan):
    if plan["enabled"] is not False:
        raise ValueError("French rehearsal must remain disabled")
    base = plan["baseline"]
    if (set(base) != {"run", "commit", "artifact", "practice_tree_sha256",
                      "rollback_native_tree_sha256", "tree_sha256", "files"}
            or type(base["run"]) is not int or base["run"] <= 0
            or not re.fullmatch(r"[a-f0-9]{40}", base["commit"])
            or base["artifact"] != "github-pages-with-practice-ui"
            or type(base["files"]) is not int or base["files"] < 3
            or any(not HEX.fullmatch(base[key]) for key in
                   ("practice_tree_sha256", "rollback_native_tree_sha256", "tree_sha256"))):
        raise ValueError("Invalid independently pinned practice and rollback baseline")
    if (practice_proof["output_tree_sha256"] != base["practice_tree_sha256"]
            or practice_proof["english_and_app_contracts_unchanged"] is not True
            or practice_proof["original_affirmation_data_unchanged"] is not True
            or rollback_proof["baseline_tree_sha256"] != base["practice_tree_sha256"]
            or rollback_proof["output_tree_sha256"] != base["rollback_native_tree_sha256"]
            or rollback_proof["unchanged_files"] != base["files"] - 3
            or set(rollback_proof["changed_routes"]) != {
                "native-apps/index.html", "es/native-apps/index.html", "pt-br/native-apps/index.html"}
            or installer_plan["enabled"] is not True
            or installer_plan["baseline_tree_sha256"] != base["practice_tree_sha256"]):
        raise ValueError("Practice, prior deployed installer, or proposed installer proof changed")
    return base


def rehearse(plan, practice_proof, rollback_proof, installer_plan, practice, output):
    base = verify_plan(plan, practice_proof, rollback_proof, installer_plan)
    result = compose(installer_plan, practice, output)
    if (result["output_tree_sha256"] != base["tree_sha256"]
            or result["unchanged_files"] != base["files"] - 3):
        # compose accepts only a new, separate owned output directory.
        shutil.rmtree(output)
        raise ValueError("Proposed exact installer-overlay baseline changed")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "practice_proof", "rollback_proof", "installer_plan", "practice", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    read_json = lambda path: json.loads(path.read_bytes())
    print(json.dumps(rehearse(read_json(args.plan), read_json(args.practice_proof),
                              read_json(args.rollback_proof), read_plan(args.installer_plan),
                              args.practice, args.output), sort_keys=True))
