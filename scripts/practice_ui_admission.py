"""Surgically admit localized Affirmations/My Morning after the Spanish repair."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil

from lxml import html

from es_library_admission import git, require_sha
from rehearse_pt_br_official_rollout import fingerprint, inventory
from rehearse_website_locale_rollout import copy_without_alias, normalized

LOCALES = ("es", "pt-br")
ROUTES = ("affirmations", "my-morning")
HTML = {f"{locale}/{route}/index.html" for locale in LOCALES for route in ROUTES}
PATHS = HTML | {f"{locale}/practice-assets/js/{name}.js" for locale in LOCALES
                for name in (f"{locale}-preview-affirmations", f"affirmations-{locale}", f"morning-{locale}")}
TAG = re.compile(rb"<title>[^<]+</title>|<meta\b[^>]+>|<script\b[^>]+></script>")


def load(path):
    plan = json.loads(path.read_bytes())
    if type(plan["enabled"]) is not bool or sorted(plan["locales"]) != list(LOCALES):
        raise ValueError("Expected explicit ES/PT bridge opt-in")
    for key, size in (("stage_parent",40), ("stage_commit",40), ("baseline_tree_sha256",64), ("output_tree_sha256",64)):
        require_sha(plan[key], size)
    if set(plan["files"]) != PATHS:
        raise ValueError("Expected exactly the reviewed two routes and three display assets per locale")
    for pin in plan["files"].values():
        require_sha(pin, 64)
    return plan


def slot(tag, path):
    node = html.fragment_fromstring(tag, parser=html.HTMLParser(encoding="utf-8"))
    if node.tag == "title":
        return "title"
    if node.tag == "meta":
        label = node.get("name") or node.get("property")
        if label in {"description", "og:title", "og:description"}:
            return label
    if node.tag == "script":
        label = (node.get("src") or "").split("?")[0].rsplit("/", 1)[-1]
        if path.split("/")[0] + "/practice-assets/js/" + label in PATHS:
            return label
    return None


def fields(data, path):
    result = {}
    for m in TAG.finditer(data):
        key = slot(m[0], path)
        if key:
            if key in result:
                raise ValueError(f"Ambiguous localized metadata or runtime control: {path}:{key}")
            result[key] = m
    return result


def patch_html(before, source_before, source_after, route):
    baseline, old, new = (fields(content, route) for content in (before, source_before, source_after))
    if baseline.keys() != old.keys() or old.keys() != new.keys() or len(new) not in {6, 7}:
        raise ValueError(f"Unexpected metadata/script slot inventory: {route}")
    data = before
    for key, m in baseline.items():
        old_stage = old[key][0]
        if m[0] != old_stage:
            raise ValueError(f"Admitted root slot deviates from the reviewed source baseline: {route}:{key}")
        data = data.replace(m[0], new[key][0], 1)
    if b"/ocf-website-staging/" in data:
        raise ValueError(f"Staging mount leaked: {route}")
    return data


def patch_payload(before, after):
    a = json.loads(before.decode().split("=",1)[1].strip().removesuffix(";"))
    b = json.loads(after.decode().split("=",1)[1].strip().removesuffix(";"))
    map_ = b.pop("categories", {})
    if a != b or len(a["lines"]) != 783 or len(map_) != 12 or any(not v.strip() for v in map_.values()):
        raise ValueError("Localized category map changed approved affirmation lines or stable IDs")
    return after


def compose(plan, baseline, source, out, *, check_output=True):
    if out.exists() or out.is_relative_to(baseline) or out.is_relative_to(source):
        raise ValueError("Need a fresh artifact path outside input directories")
    if (git(source, "rev-parse", "HEAD") != plan["stage_commit"] or
        git(source, "rev-parse", "HEAD^") != plan["stage_parent"] or git(source, "status", "--porcelain")):
        raise ValueError("Expected exact clean staging merge and its reviewed parent")
    stage_paths = set(git(source, "diff", "--name-only", "HEAD^", "HEAD", "--", "es", "pt-br").splitlines())
    if stage_paths != PATHS:
        raise ValueError("Unapproved staged locale path added or omitted")
    before = inventory(baseline)
    if fingerprint(before) != plan["baseline_tree_sha256"]:
        raise ValueError("Only the freshly admitted Spanish+Portuguese baseline may be extended")
    updates = {}
    for name, digest in plan["files"].items():
        path = source / name
        if path.is_symlink() or not path.is_file() or name not in before:
            raise ValueError(f"Unexpected staged path: {name}")
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Staged source drift: {name}")
        candidate = normalized(raw)
        if name in HTML:
            old_file = normalized(git(source, "show", plan["stage_parent"] + ":" + name).encode())
            candidate = patch_html((baseline / name).read_bytes(), old_file, candidate, name)
        elif name.endswith("-preview-affirmations.js"):
            candidate = patch_payload((baseline / name).read_bytes(), candidate)
        updates[name] = candidate
    try:
        shutil.copytree(baseline, out, copy_function=copy_without_alias)
        for name,data in updates.items():
            p = out / name
            p.unlink()
            p.write_bytes(data)
        expected = before | {name: sha256(data).hexdigest() for name, data in updates.items()}
        if inventory(baseline) != before or inventory(out) != expected:
            raise ValueError("Unapproved file or baseline changed")
        actual = fingerprint(expected)
        if check_output and actual != plan["output_tree_sha256"]:
            raise ValueError("Fresh root artifact did not reproduce the independently approved tree")
    except BaseException:
        if out.exists():
            shutil.rmtree(out)
        raise
    return {"stage_commit": plan["stage_commit"], "localized_paths": sorted(updates),
            "unchanged_files": len(before) - len(updates), "output_tree_sha256": actual,
            "english_and_app_contracts_unchanged": True, "original_affirmation_data_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    for key in ("baseline", "source", "out"):
        parser.add_argument(key, type=lambda p: Path(p).resolve(), nargs="?")
    parser.add_argument("--measure", action="store_true", help="Independent local digest measurement, never used in Pages")
    args = parser.parse_args()
    plan = load(args.plan)
    if args.baseline is None:
        print(f"enabled={str(plan['enabled']).lower()}\nstage_commit={plan['stage_commit']}")
    else:
        print(json.dumps(compose(plan, args.baseline,args.source,args.out,check_output=not args.measure),sort_keys=True))
