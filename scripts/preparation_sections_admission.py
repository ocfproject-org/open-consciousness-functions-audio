"""Apply only verified equivalent Preparation section routing to the Pages artifact."""

import argparse
from hashlib import file_digest, sha256
from html import escape, unescape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


ROUTES = {"preparation-learning/index.html": "en-US", "es/preparation-learning/index.html": "es",
          "pt-br/preparation-learning/index.html": "pt-BR"}
RUNTIME = "staging-language.js"
ADDED = "preparation-section-language.js"
REGISTRY = "tools/locale-sections.json"
STAGE = b"/ocf-website-staging/"
SCRIPT = re.compile(rb'<script\b[^>]*\bdata-locale-config=(?P<q>[\'"])(?P<data>.*?)(?P=q)[^>]*>')
ANCHOR = re.compile(r"[a-z][a-z0-9-]*")
APP_CONTRACTS = ("catalog.json", "documentation-index.json", "source.json",
                 "assets/data/smart-play/registry.json")


def git(path, *args):
    return subprocess.check_output(["git", "-C", path, *args])


def digest(data):
    return sha256(data).hexdigest()


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Need a regular Pages artifact")
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("Unexpected artifact member")
        if path.is_file():
            with path.open("rb") as stream:
                files[path.relative_to(root).as_posix()] = file_digest(stream, "sha256").hexdigest()
    return files


def fingerprint(files):
    return digest(json.dumps(files, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def read_plan(path):
    plan = json.loads(path.read_bytes())
    if type(plan["enabled"]) is not bool or set(plan["files"]) != (ROUTES.keys() | {RUNTIME, REGISTRY}):
        raise ValueError("Need explicit activation and exact stage input scope")
    for key in ("stage_commit", "stage_parent", "baseline_tree_sha256", "output_tree_sha256"):
        size = 40 if key.startswith("stage_") else 64
        if not re.fullmatch("[0-9a-f]{%s}" % size, plan[key]):
            raise ValueError(f"Invalid pin: {key}")
    if not all(re.fullmatch("[0-9a-f]{64}", pin) for pin in plan["files"].values()):
        raise ValueError("Invalid staged file pin")
    return plan


class IDs(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.ids = []
        self.feed(body.decode())

    def handle_starttag(self, tag, attrs):
        self.ids.extend(value for key, value in attrs if key == "id")


def fields(data):
    match, = SCRIPT.finditer(data)
    return match, json.loads(unescape(match["data"].decode()))


def patch_route(root, old, new, name, registry):
    baseline_slot, baseline_config = fields(root)
    old_root = old.replace(STAGE, b"/")
    old_slot, old_config = fields(old_root)
    new_root = new.replace(STAGE, b"/")
    new_slot, new_config = fields(new_root)
    if old_config != baseline_config or new_config.pop("sections", None) != registry or new_config != baseline_config:
        raise ValueError(f"Only the vetted section map may change: {name}")
    if old_root[:old_slot.start()] + old_root[old_slot.end():] != new_root[:new_slot.start()] + new_root[new_slot.end():]:
        raise ValueError(f"Stage altered unrelated HTML: {name}")
    current = ROUTES[name]
    if baseline_config["current"] != current or b'/staging-language.js?v=1' not in baseline_slot[0]:
        raise ValueError(f"Unexpected official route or runtime baseline: {name}")
    ids = IDs(root).ids
    for section in registry.values():
        anchor = section["anchors"].get(current) or section["fallbacks"].get(current)
        if not anchor or not ANCHOR.fullmatch(anchor) or ids.count(anchor) != 1:
            raise ValueError(f"Missing or duplicate released anchor: {name} #{anchor}")
    baseline_config["sections"] = registry
    data = escape(json.dumps(baseline_config, separators=(",", ":")), quote=True).encode()
    start, end = baseline_slot.span("data")
    offset = baseline_slot.start()
    tag = (baseline_slot[0][:start-offset] + data + baseline_slot[0][end-offset:]).replace(
        b'/staging-language.js?v=1', b'/' + ADDED.encode() + b'?v=1', 1
    )
    return root[:baseline_slot.start()] + tag + root[baseline_slot.end():]


def compose(plan, baseline, stage, out, measure=False):
    if out.exists() or out.is_relative_to(stage) or out.is_relative_to(baseline):
        raise ValueError("Need a new sibling artifact directory")
    if (git(stage, "rev-parse", "HEAD").decode().strip() != plan["stage_commit"]
        or git(stage, "rev-parse", "HEAD^").decode().strip() != plan["stage_parent"]
        or git(stage, "status", "--porcelain")):
        raise ValueError("Unexpected staging revision, parent or local modifications")
    original = inventory(baseline)
    if fingerprint(original) != plan["baseline_tree_sha256"] or ADDED in original:
        raise ValueError("Wrong verified Pages baseline")
    files = {name: git(stage, "show", f"HEAD:{name}") for name in plan["files"]}
    if any(digest(raw) != plan["files"][name] for name, raw in files.items()):
        raise ValueError("Verified stage source content drift")
    if git(stage, "show", f"HEAD^:{RUNTIME}") != (baseline / RUNTIME).read_bytes():
        raise ValueError("Stage runtime parent is not the published runtime")
    sections, = json.loads(files[REGISTRY]).values()
    changes = {name: patch_route((baseline / name).read_bytes(),
                                  git(stage, "show", f"HEAD^:{name}"), files[name], name, sections)
               for name in ROUTES}
    changes[ADDED] = files[RUNTIME]
    expected = original | {name: digest(body) for name, body in changes.items()}
    expected_tree = fingerprint(expected)
    if not measure and expected_tree != plan["output_tree_sha256"]:
        raise ValueError("Candidate Pages artifact has not been independently pinned")
    try:
        shutil.copytree(baseline, out, copy_function=os.link)
        for name, body in changes.items():
            path = out / name
            path.unlink(missing_ok=True)
            path.write_bytes(body)
        if inventory(out) != expected or inventory(baseline) != original:
            raise ValueError("Unapproved artifact or baseline changes detected")
    except BaseException:
        if out.exists():
            shutil.rmtree(out)
        raise
    return {"output_tree_sha256": expected_tree, "changed_paths": sorted(changes),
            "unchanged_existing_files": len(original) - len(ROUTES),
            "app_contracts": {name: original[name] for name in APP_CONTRACTS}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    for key in ("baseline", "stage", "out"):
        parser.add_argument(key, type=lambda path: Path(path).resolve(), nargs="?")
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()
    plan = read_plan(args.plan)
    if args.baseline is None:
        print(f"enabled={str(plan['enabled']).lower()}\nstage_commit={plan['stage_commit']}")
    else:
        print(json.dumps(compose(plan, args.baseline, args.stage, args.out, args.measure), sort_keys=True))
