"""Read the separately approved French Pages activation boundary."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re


def read(rollout, rehearsal):
    p = json.loads(rollout.read_bytes())
    if set(p) != {"enabled", "rehearsal_plan_sha256", "baseline_tree_sha256", "candidate_tree_sha256"}:
        raise ValueError("Unexpected French rollout fields")
    if type(p["enabled"]) is not bool:
        raise ValueError("French rollout requires an explicit boolean")
    for field in ("rehearsal_plan_sha256", "baseline_tree_sha256", "candidate_tree_sha256"):
        if not isinstance(p[field], str) or not re.fullmatch(r"[a-f0-9]{64}", p[field]):
            raise ValueError(f"Invalid exact tree/source pin: {field}")
    raw = rehearsal.read_bytes()
    plan = json.loads(raw)
    if (sha256(raw).hexdigest() != p["rehearsal_plan_sha256"] or plan["enabled"] is not False
            or plan["baseline"]["tree_sha256"] != p["baseline_tree_sha256"]
            or plan["candidate"]["tree_sha256"] != p["candidate_tree_sha256"]):
        raise ValueError("Rollout differs from the independently verified non-deploying rehearsal")
    source = plan["source"]
    refs = {"core": source["core_revision"], "app": source["app_revision"],
            "preparation": source["preparation"]["stage_commit"]}
    if any(not isinstance(v, str) or not re.fullmatch(r"[a-f0-9]{40}", v) for v in refs.values()):
        raise ValueError("Exact public source commits required")
    return {"enabled": str(p["enabled"]).lower(), **refs,
            "baseline": p["baseline_tree_sha256"], "candidate": p["candidate_tree_sha256"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rollout", type=Path)
    parser.add_argument("rehearsal", type=Path)
    args = parser.parse_args()
    for name, value in read(args.rollout, args.rehearsal).items():
        print(f"{name}={value}")
