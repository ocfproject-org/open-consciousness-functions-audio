"""Fail-closed admission reader for the separately approved zh-Hans Pages overlay.

The ordinary registry remains planned. This reader alone cannot enable
locales; an enabled activation additionally needs exact downstream release
and installed acceptance pins and the same-run four-locale artifact proof.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re


def exact_hex(value, width):
    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{width}}}", value)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(rollout, rehearsal):
    p = json.loads(rollout.read_bytes())
    require(set(p) == {"enabled", "rehearsal_plan_sha256", "baseline_tree_sha256", "candidate_tree_sha256"}
            and type(p["enabled"]) is bool, "Invalid Chinese rollout shape")
    require(all(exact_hex(p[k], 64) for k in p if k != "enabled"), "Invalid exact rollout hash")
    raw = rehearsal.read_bytes()
    plan = json.loads(raw)
    require(sha256(raw).hexdigest() == p["rehearsal_plan_sha256"] and plan["enabled"] is False,
            "Rollout differs from disabled independently reviewed rehearsal")
    require(p["baseline_tree_sha256"] == plan["baseline"]["tree_sha256"]
            and p["candidate_tree_sha256"] == plan["candidate"]["tree_sha256"], "Rollout tree pins changed")
    require(plan["locale"] == {
        "tag": "zh-Hans", "route": "zh-hans", "direction": "ltr", "display_name": "简体中文",
        "fallback": "en-US", "browser_bases": ["zh"],
        "automatic_scripts_regions": ["zh", "zh-Hans", "zh-CN", "zh-SG"], "traditional_fallback": True,
    }, "Locale routing contract changed")
    source = plan["source"]
    for field in ("audio_revision", "audio_tree", "core_revision", "core_tree"):
        require(exact_hex(source[field], 40), f"Invalid source pin: {field}")
    for field in ("audio_source_closure_sha256", "core_source_closure_sha256",
                  "core_effective_cue_map_sha256", "core_complete_session_receipt_sha256",
                  "app_projection_review_sha256"):
        require(exact_hex(source[field], 64), f"Invalid source proof pin: {field}")
    payload = source["payload"]
    require(set(payload) == {
        "assets/personal/provisional/zh-Hans.json",
        "assets/catalog/preparation-locales-draft/zh-Hans.json",
        "assets/catalog/function-locales-draft/zh-Hans.json",
        "assets/practice/morning-cues-zh-Hans.json",
        "assets/practice/affirmations-zh-Hans.json",
        "assets/practice/historical-morning-cues.json",
    } and all(exact_hex(v, 64) for v in payload.values()), "Exact Chinese payload inventory changed")
    base = plan["baseline"]
    cand = plan["candidate"]
    require(exact_hex(base["commit"], 40) and exact_hex(base["proof_sha256"], 64)
            and type(base["run"]) is int and base["run"] > 0
            and base["pages_artifact"] == "github-pages-with-french"
            and base["files"] == 1274, "Four-language rollback baseline invalid")
    require(cand["files"] == 1448 and cand["existing_route_controls"] == 356
            and cand["zh_hans_routes"] == 89 and cand["zh_hans_files"] == 172,
            "Five-language route/file scope changed")
    app = source["app_release"]
    if p["enabled"]:
        require(isinstance(app, dict), "Cannot activate without exact admitted downstream App release")
    if app is not None:
        require(type(app) is dict and set(app) == {
            "revision", "version", "build", "stage_receipt_sha256",
            "installed_acceptance_sha256", "installed_acceptance_path"
        }, "Invalid downstream App release gate")
        require(exact_hex(app["revision"], 40)
                and exact_hex(app["stage_receipt_sha256"], 64)
                and exact_hex(app["installed_acceptance_sha256"], 64)
                and isinstance(app["version"], str) and re.fullmatch(r"0\.1\.0-alpha\.[1-9][0-9]*", app["version"])
                and type(app["build"]) is int and app["build"] > 0
                and isinstance(app["installed_acceptance_path"], str)
                and re.fullmatch(r"docs/localization/zh-hans-admission/[a-z0-9.-]+\.json", app["installed_acceptance_path"]),
                "App source, release, installed acceptance and staging pins are required")
    return {
        "enabled": str(p["enabled"]).lower(), "core": source["core_revision"],
        "audio": source["audio_revision"], "app": app["revision"] if app else "",
        "app-version": app["version"] if app else "", "app-build": str(app["build"]) if app else "",
        "baseline": p["baseline_tree_sha256"], "candidate": p["candidate_tree_sha256"]
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rollout", type=Path)
    parser.add_argument("rehearsal", type=Path)
    args = parser.parse_args()
    for name, value in read(args.rollout, args.rehearsal).items():
        print(f"{name}={value}")
