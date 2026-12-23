"""Read/verify explicit Portuguese Pages admission; never deploy."""
import argparse
import json
from pathlib import Path
import re
import tarfile

import rehearse_pt_br_official_rollout as composer


def pinned_hex(value, count):
    if not isinstance(value, str) or not re.fullmatch(f"[0-9a-f]{{{count}}}", value):
        raise ValueError(f"Expected exactly {count} hexadecimal characters")
    return value


def load_plan(path):
    plan = json.loads(path.read_text(encoding="utf-8"))
    if (type(plan.get("enabled")) is not bool or
            (plan.get("locale"), plan.get("status"), plan.get("fallback")) !=
            ("pt-BR", "provisional", "en-US") or plan.get("indexable") is not False):
        raise ValueError("Expected explicit provisional, noindex Brazilian Portuguese opt-in")
    baseline = plan["compact_baseline"]
    if (baseline["artifact"] != "github-pages-with-locales" or
            any(type(baseline[key]) is not int or baseline[key] <= 0 for key in ("run_id", "attempt"))):
        raise ValueError("Expected exact compact English/Spanish baseline artifact")
    return {"enabled": str(plan["enabled"]).lower(),
            "stage_commit": pinned_hex(plan["staging_commit"], 40),
            "stage_sha256": pinned_hex(plan["staging_tree_sha256"], 64),
            "baseline_run": baseline["run_id"], "baseline_attempt": baseline["attempt"],
            "baseline_commit": pinned_hex(baseline["source_commit"], 40),
            "baseline_artifact": baseline["artifact"],
            "baseline_sha256": pinned_hex(baseline["tree_sha256"], 64),
            "output_sha256": pinned_hex(plan["output_tree_sha256"], 64)}


def project(plan, baseline, source, work):
    work.mkdir(exist_ok=False)
    stage = work / "stage"
    stage.mkdir()
    archive = work / "stage.tar"
    import subprocess
    with archive.open("wb") as stream:
        subprocess.run(["git", "-C", source, "archive", plan["stage_commit"]],
                       stdout=stream, check=True)
    try:
        with tarfile.open(archive) as tar:
            for member in tar:
                if not member.isfile() and not member.isdir():
                    raise ValueError("Unexpected nonregular member in pinned staging archive")
                tar.extract(member, stage, filter="data")
    finally:
        archive.unlink()
    proof = composer.rehearse(baseline, stage, source, work / "site",
                              stage_commit=plan["stage_commit"],
                              baseline_sha256=plan["baseline_sha256"],
                              stage_sha256=plan["stage_sha256"])
    if proof["output_sha256"] != plan["output_sha256"]:
        raise ValueError("Portuguese root output differs from the independently admitted artifact")
    (work / "proof.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def unpack_archive(archive, output):
    output.mkdir(exist_ok=False)
    with tarfile.open(archive) as tar:
        for member in tar:
            if not member.isfile() and not member.isdir():
                raise ValueError("Unexpected nonregular member in compact Pages artifact")
            tar.extract(member, output, filter="data")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    modes.add_parser("plan").add_argument("file", type=Path)
    compose = modes.add_parser("compose")
    for name in ("file", "baseline", "source", "work"):
        compose.add_argument(name, type=lambda path: Path(path).resolve())
    unpack = modes.add_parser("unpack")
    unpack.add_argument("archive", type=Path)
    unpack.add_argument("output", type=Path)
    args = vars(p.parse_args())
    mode = args.pop("mode")
    if mode == "unpack":
        unpack_archive(**args)
    else:
        plan = load_plan(args.pop("file"))
        if mode == "plan":
            for key, value in plan.items():
                print(f"{key}={value}")
        else:
            project(plan, **args)
