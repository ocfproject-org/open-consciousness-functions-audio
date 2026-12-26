"""Verify exact source revisions and downstream text before a private generation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def validate_installed(installed, expected):
    require(installed.get("schema") == 1 and installed.get("status") == "installed-artifact-verified"
            and installed.get("production_authorized") is True
            and installed.get("app_revision") == expected["revision"]
            and installed.get("version_name") == expected["version"]
            and installed.get("version_code") == expected["build"]
            and installed.get("locale") == "zh-Hans"
            and installed.get("passed") is True,
            "A provisional or fixture receipt is not downstream installed acceptance")
    packages = installed.get("installed_packages")
    require(isinstance(packages, list) and len(packages) >= 2,
            "Installed acceptance must identify actual Preview and Google Play artifacts")
    import re
    require(all(isinstance(p, dict) and isinstance(p.get("sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", p["sha256"])
                and isinstance(p.get("native_receipt_sha256"), str)
                and re.fullmatch(r"[0-9a-f]{64}", p["native_receipt_sha256"])
                and isinstance(p.get("package"), str) and p["package"].strip()
                and p.get("locale") == "zh-Hans" and p.get("passed") is True
                and isinstance(p.get("device"), str) and p["device"].strip()
                and p.get("existing_locale_parity") is True
                and p.get("original_recording_preserved") is True for p in packages),
            "Installed artifacts require actual hashes, device, locale and previous-locale parity")
    require({"preview", "google-play"} <= {p.get("channel") for p in packages},
            "Matching Preview and Play installed acceptance is required")


def verify(plan, core, audio, payload, app=None, admission_root=None):
    require(plan["enabled"] is False, "Only a non-deploying rehearsal may generate output")
    source = plan["source"]
    for root, prefix in [(core, "core"), (audio, "audio")]:
        rev, tree = source[prefix + "_revision"], source[prefix + "_tree"]
        require(git(root, "rev-parse", "HEAD") == rev
                and git(root, "rev-parse", "HEAD^{tree}") == tree
                and git(root, "status", "--porcelain") == "", f"Exact clean {prefix} source is required")
    for rel, expected in source["payload"].items():
        require(digest(payload / rel) == expected, "Payload source digest mismatch: " + rel)
    aff = json.loads((payload / "assets/practice/affirmations-zh-Hans.json").read_bytes())
    draft_path = audio / "docs/localization/affirmations-drafts/zh-Hans.json"
    draft = json.loads(draft_path.read_bytes())
    require(aff["locale"] == "zh-Hans" and len(aff["entries"]) == 783
            and aff["entries"] == draft["entries"]
            and aff["translationSha256"] == digest(draft_path)
            and aff["sourceSha256"] == digest(audio / "site/assets/js/affirmations-data.js"),
            "Audio affirmation source differs from the exact 783-entry projection")
    history = payload / "assets/practice/historical-morning-cues.json"
    require(history.read_bytes() == (audio / "docs/localization/drafts/zh-Hans/historical-morning-cues-candidate.json").read_bytes(),
            "Historical source changed")
    historical = json.loads(history.read_bytes())
    require(len(historical["rows"]) == 65 and all("zh-Hans" in r for r in historical["rows"].values()),
            "Historical source coverage changed")
    if app is None:
        require(source["app_release"] is None, "Local review cannot substitute for an admitted App release")
        return
    expected = source["app_release"]
    require(expected is not None and git(app, "rev-parse", "HEAD") == expected["revision"]
            and git(app, "status", "--porcelain") == "", "Actual pinned downstream App clean source required")
    require(git(app, "rev-parse", "refs/tags/v" + expected["version"] + "^{commit}") == expected["revision"],
            "App source must match the actual release tag")
    require(admission_root is not None, "Explicit website admission evidence root required")
    acceptance = admission_root / expected["installed_acceptance_path"]
    require(acceptance.resolve().is_relative_to(admission_root.resolve()), "Installed acceptance path escapes website source")
    require(digest(acceptance) == expected["installed_acceptance_sha256"], "Installed acceptance receipt mismatch")
    validate_installed(json.loads(acceptance.read_bytes()), expected)
    receipt_path = payload / "assets/locale-package/receipt.json"
    require(digest(receipt_path) == expected["stage_receipt_sha256"], "Exact staged package receipt mismatch")
    receipt = json.loads(receipt_path.read_bytes())
    require(receipt["schema"] == 1 and receipt["channel"] == "github-linux-deb"
            and receipt["package"] == "ocf-preview" and receipt["status"] == "provisional-text"
            and receipt["official_localized_audio_available"] is False
            and receipt["locales"] == ["es", "pt-BR", "fr", "zh-Hans"]
            and receipt["app_revision"] == expected["revision"]
            and receipt["version_name"] == expected["version"] and receipt["version_code"] == expected["build"],
            "Downstream package identity or locale inventory changed")
    require(len(receipt["english"]) == 5 and len(receipt["localized"]) == 33
            and len(receipt["provenance"]) == 8
            and receipt["provenance"]["core_zh_hans"] == source["core_revision"]
            and receipt["provenance"]["audio_zh_hans"] == source["audio_revision"],
            "Downstream source provenance changed")
    for rel, expected_sha in source["payload"].items():
        require(receipt["localized"].get(rel) == expected_sha, "Downstream staged pack digest mismatch: " + rel)
    for group in ("english", "localized"):
        for rel, expected_sha in receipt[group].items():
            require(not Path(rel).is_absolute() and ".." not in Path(rel).parts
                    and digest(payload / rel) == expected_sha, "Downstream receipt asset changed: " + rel)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "core", "audio", "payload"):
        p.add_argument(name, type=Path)
    p.add_argument("--app", type=Path)
    p.add_argument("--admission-root", type=Path)
    args = p.parse_args()
    verify(json.loads(args.plan.read_bytes()), args.core.resolve(), args.audio.resolve(),
           args.payload.resolve(), args.app.resolve() if args.app else None,
           args.admission_root.resolve() if args.admission_root else None)
    print("Exact merged Audio/Core and downstream text payload verified; no deployment.")
