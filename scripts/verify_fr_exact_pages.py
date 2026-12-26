"""Verify an independently pinned private French Pages tree without deployment."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil

# The published artifact is mounted at the root, never the staging prefix.
os.environ["OCF_TEST_SITE_MOUNT"] = "/"
from rehearse_fr_routing import add_existing, config_of, doc, verify  # noqa: E402
from preparation_sections_admission import inventory, fingerprint  # noqa: E402
from rehearse_fr_preparation_sections import ADDED, PINNED, ROUTES, patch_route  # noqa: E402

RECEIPT = "french-routing-receipt.json"


def digest(raw):
    return sha256(raw).hexdigest()


def verify_candidate(plan, baseline, proof, candidate, pinned, output):
    if plan["enabled"] is not False:
        raise ValueError("Rehearsal cannot deploy")
    if output.exists() or any(output.is_relative_to(p) for p in (baseline, candidate)):
        raise ValueError("Output must be a fresh independent directory")
    original = inventory(baseline)
    base = plan["baseline"]
    if (len(original) != base["files"] or fingerprint(original) != base["tree_sha256"]
            or json.loads(proof.read_bytes())["output_tree_sha256"] != base["tree_sha256"]):
        raise ValueError("Wrong independently verified deployment baseline")

    files = {name: (pinned / name).read_bytes() for name in PINNED}
    if {name: digest(raw) for name, raw in files.items()} != PINNED:
        raise ValueError("Preparation source changed")
    sections, = json.loads(files["locale-sections.json"]).values()
    sections["preparation.transcript"]["anchors"]["fr"] = "guion-fr"

    paths = [p.relative_to(baseline) for p in baseline.rglob("index.html")
             if p.relative_to(baseline).parts[0] not in {"es", "pt-br", "fr", "experiments"}]
    spec = plan["candidate"]
    if len(paths) != spec["french_routes"]:
        raise ValueError("English route inventory changed")
    if {p.as_posix() for p in paths} != {p.relative_to(candidate / "fr").as_posix()
                                       for p in (candidate / "fr").rglob("index.html")}:
        raise ValueError("French route inventory changed")
    expected_controls = {}
    for path in paths:
        suffix = path.as_posix().removesuffix("index.html")
        targets = {"en-US": "/" + suffix, "es": "/es/" + suffix, "pt-BR": "/pt-br/" + suffix}
        for locale, prefix in (("en-US", ""), ("es", "es"), ("pt-BR", "pt-br")):
            name = (Path(prefix) / path).as_posix()
            body, expected = add_existing((baseline / name).read_bytes(), locale, targets)
            if name in ROUTES:
                body = patch_route(body, locale, sections)
            if (candidate / name).read_bytes() != body:
                raise ValueError(f"Unapproved existing route changes: {name}")
            expected_controls[name] = digest(body)
        french_page = doc((candidate / "fr" / path).read_bytes())
        verify(french_page, "fr", expected, fr=True)
        if french_page.get("lang") != "fr":
            raise ValueError("Wrong French document language")
        if path.as_posix() == "preparation-learning/index.html" and config_of(french_page)["sections"] != sections:
            raise ValueError("French Preparation section mapping changed")
    if len(expected_controls) != spec["existing_route_controls"]:
        raise ValueError("Wrong existing route-control scope")
    actual = inventory(candidate)
    added = actual.keys() - original.keys()
    french = {name for name in added if name.startswith("fr/")}
    if (len(french) != spec["french_files"] or added - french != {ADDED, RECEIPT}
            or (candidate / ADDED).read_bytes() != files["staging-language.js"]):
        raise ValueError("Unexpected French or runtime files")
    expected = original | expected_controls | {name: actual[name] for name in added}
    if actual != expected:
        raise ValueError("Unapproved modification or deletion of existing files")
    expected.pop(RECEIPT)
    if len(expected) != spec["files"] or fingerprint(expected) != spec["tree_sha256"]:
        raise ValueError("Private candidate differs from independently pinned output tree")
    # Copy the deployment-shaped tree, not the private route-proof file.
    shutil.copytree(candidate, output, ignore=lambda path, _: [RECEIPT] if Path(path) == candidate else [])
    if inventory(output) != expected or inventory(baseline) != original:
        raise ValueError("Artifact or source mutated")
    return {"scope": "non-deploying French exact-tree rehearsal",
            "production_authorized": False, "baseline_tree_sha256": base["tree_sha256"],
            "candidate_tree_sha256": spec["tree_sha256"], "existing_route_controls": len(expected_controls),
            "unchanged_existing_files": len(original) - len(expected_controls), "french_files": len(french),
            "total_files": len(expected)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "baseline", "proof", "candidate", "pinned", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(verify_candidate(json.loads(args.plan.read_bytes()), args.baseline.resolve(),
                                     args.proof.resolve(), args.candidate.resolve(),
                                     args.pinned.resolve(), args.output.resolve()), sort_keys=True))
