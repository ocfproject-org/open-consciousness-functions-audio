"""Admit the independently checked Spanish library repair after Portuguese Pages."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess

from rehearse_pt_br_official_rollout import fingerprint, inventory
from rehearse_website_locale_rollout import (
    PICKER_CSS, STAGED_PICKER, copy_without_alias, normalized,
    open_doc,
)

DYNAMIC = re.compile(rb'<script\b(?=[^>]*\bdata-locale-config=)[^>]*>\s*</script>', re.S)
TRANSCRIPT = "es/transcriptions/preparation-learning-es.txt"
EXCLUDED = "es/listening/stereo-check/index.html"
ORIGINAL_MEDIA = (
    "//main//a[contains(@href,'/releases/download/')]/@href",
    "//main//audio/@data-session-locale",
    "//main//audio/@data-format-sources",
    "//main//*[@data-transcript-src]/@data-transcript-src",
)


def git(source, *args):
    return subprocess.check_output(["git", "-C", source, *args]).decode().strip()


def require_sha(value, size):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{%d}" % size, value):
        raise ValueError(f"Expected {size}-digit hexadecimal revision/digest")
    return value


def load(plan_path):
    plan = json.loads(plan_path.read_bytes())
    if type(plan["enabled"]) is not bool or plan["locale"] != "es":
        raise ValueError("Spanish activation requires an explicit boolean opt-in")
    for key, size in (("stage_commit", 40), ("stage_parent", 40), ("baseline_tree_sha256", 64), ("output_tree_sha256", 64)):
        require_sha(plan[key], size)
    for name, pin in plan["files"].items():
        path = PurePosixPath(name)
        if len(path.parts) < 2 or path.parts[0] != "es" or ".." in path.parts or name == EXCLUDED:
            raise ValueError(f"Unexpected Spanish patch member: {name}")
        if not (path.name == "index.html" or name in {
            "es/browse.js", "es/assets/ui/editions.js", "es/practice-assets/js/docs-es.js", TRANSCRIPT
        }):
            raise ValueError(f"Unexpected Spanish content or runtime path: {name}")
        require_sha(pin, 64)
    if TRANSCRIPT not in plan["files"]:
        raise ValueError("Missing complete standalone Spanish Preparation script")
    return plan


def single(pattern, data, relative):
    matches = list(pattern.finditer(data))
    if len(matches) != 1:
        raise ValueError(f"Missing or ambiguous locale control on {relative}")
    return matches[0]


def identity(doc):
    return [sorted(doc.xpath(xp)) for xp in ORIGINAL_MEDIA]


def compose(plan, baseline, source, out, *, check_output=True):
    if out.exists() or out.is_relative_to(baseline) or out.is_relative_to(source):
        raise ValueError("Need a fresh output outside both input directories")
    if (git(source, "rev-parse", "HEAD") != plan["stage_commit"] or
            git(source, "rev-parse", "HEAD^") != plan["stage_parent"] or
            git(source, "status", "--porcelain")):
        raise ValueError("Need the exact clean Spanish staging merge and reviewed parent")
    changed = set(git(source, "diff", "--name-only", plan["stage_parent"], plan["stage_commit"], "--", "es").splitlines())
    if changed != set(plan["files"]):
        raise ValueError("Spanish staging change inventory differs from approval")
    before = inventory(baseline)
    if fingerprint(before) != plan["baseline_tree_sha256"] or "pt-br/index.html" not in before:
        raise ValueError("Spanish repair requires the exact independently admitted Portuguese artifact")
    updates = {}
    for relative, pin in plan["files"].items():
        origin = source / relative
        if origin.is_symlink() or not origin.is_file():
            raise ValueError(f"Unexpected staging member {relative}")
        raw = origin.read_bytes()
        if sha256(raw).hexdigest() != pin:
            raise ValueError(f"Unexpected stage bytes in {relative}")
        if (relative in before) != (relative != TRANSCRIPT):
            raise ValueError(f"Unexpected original page or asset collision: {relative}")
        repaired = normalized(raw)
        if relative.endswith(".html"):
            original = (baseline / relative).read_bytes()
            repaired = repaired.replace("Sitio de pruebas · Traducción provisional".encode(), "Traducción provisional".encode())
            if PICKER_CSS not in original:
                raise ValueError(f"Missing admitted compact picker CSS: {relative}")
            repaired = re.sub(rb'<link\b[^>]*\bhref=["\']/locale-switch-preview\.css[^>]+>', b'', repaired)
            repaired = repaired.replace(b"</head>", PICKER_CSS + b"</head>", 1)
            for pattern in (STAGED_PICKER, DYNAMIC):
                existing = single(pattern, original, relative)
                candidate = single(pattern, repaired, relative)
                repaired = repaired[:candidate.start()] + existing[0] + repaired[candidate.end():]
            from rehearse_pt_br_official_rollout import doc
            parsed = doc(repaired)
            if parsed.get("lang") != "es" or not parsed.xpath("//meta[@name='robots' and contains(@content,'noindex')]"):
                raise ValueError(f"Spanish provisional attributes changed: {relative}")
            if identity(parsed) != identity(open_doc(baseline / relative)):
                raise ValueError(f"Original recording/transcript identity changed: {relative}")
        if b"/ocf-website-staging/" in repaired:
            raise ValueError(f"Staging mount leaked into the official artifact: {relative}")
        updates[relative] = repaired
    try:
        shutil.copytree(baseline, out, copy_function=copy_without_alias)
        for name, data in updates.items():
            destination = out / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.unlink(missing_ok=True)
            destination.write_bytes(data)
        expected = before | {name: sha256(data).hexdigest() for name, data in updates.items()}
        if inventory(baseline) != before or inventory(out) != expected:
            raise ValueError("Overlay changed a file outside its exact admitted patch")
        value = fingerprint(expected)
        if check_output and value != plan["output_tree_sha256"]:
            raise ValueError("Spanish official root output differs from the independently verified tree")
    except BaseException:
        if out.exists():
            shutil.rmtree(out)
        raise
    return {"locale": "es", "stage_commit": plan["stage_commit"], "spanish_paths": len(updates),
            "preserved_original_files": len(before.keys() - updates.keys()),
            "output_tree_sha256": value, "portuguese_unchanged": True,
            "english_and_app_inputs_unchanged": True, "spanish_stereo_unchanged": True}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    for key in ("baseline", "source", "out"):
        p.add_argument(key, type=lambda arg: Path(arg).resolve(), nargs="?")
    p.add_argument("--measure", action="store_true",
                   help="Independent local digest measurement; never used by Pages")
    a = p.parse_args()
    plan = load(a.plan)
    if a.baseline is None:
        print(f"enabled={str(plan['enabled']).lower()}\nstage_commit={plan['stage_commit']}")
    else:
        print(json.dumps(compose(plan, a.baseline, a.source, a.out, check_output=not a.measure), sort_keys=True))
