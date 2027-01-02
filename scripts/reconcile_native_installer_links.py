"""Stage a review-only installer refresh from anonymous public release bytes.

The source checkout, admitted artifact trees and deployment gates are read-only.
A separate, fresh output contains source candidates and an evidence receipt.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import ZipFile

from native_apps_download_overlay import read_pins
from preparation_sections_admission import inventory, fingerprint
from review_native_installer_links import (
    ROOT, TAG, PLATFORMS, asset_record, checked_checksum, names, published_floors,
    release_records, require,
)

SOURCE = Path(__file__).resolve().parents[1]
DOCS = Path("docs/localization")
PINS = DOCS / "native-apps-release-pins.json"
PLAN = DOCS / "native-apps-download-overlay.json"
FRENCH = DOCS / "drafts/fr/native-apps.md"
REHEARSAL = DOCS / "fr-pages-rehearsal.json"
ROLLOUT = DOCS / "fr-pages-rollout.json"
ORDINARY = tuple(slot for slot in PLATFORMS if slot != "iphone-ipa")
PAIR_ABI = {"android-arm64": "arm64-v8a", "android-x64": "x86_64"}
ABI = PAIR_ABI | {"android-armv7": "armeabi-v7a"}
SIGNER = "768a3401447d67b780010c0b2cd14b12cd294fd5f4fe9a3c3935b6894672e88c"
API = "https://api.github.com/repos/ocfproject-org/ocf-app"
API_LIMIT = 4 * 1024 * 1024
PACKAGE_LIMIT = 512 * 1024 * 1024
HOSTS = {"api.github.com", "github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"}
ROUTES = ("native-apps/index.html", "es/native-apps/index.html", "pt-br/native-apps/index.html")
ALL_ROUTES = (*ROUTES, "fr/native-apps/index.html")


def digest(raw):
    return sha256(raw).hexdigest()


def tag(version):
    return f"v0.1.0-alpha.{version}"


def url(version, name):
    return f"{ROOT}/download/{tag(version)}/{name}"


def safe_url(value):
    parsed = urlsplit(value)
    require(parsed.scheme == "https" and parsed.hostname in HOSTS
            and parsed.port in (None, 443) and not parsed.username and not parsed.password
            and not parsed.fragment, "Unexpected public release URL or redirect")
    return value


class PublicRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, safe_url(newurl))


def public_read(value, limit, output=None):
    """Anonymous bounded stream; redirect hosts are explicitly constrained."""
    opener = build_opener(PublicRedirects())
    request = Request(safe_url(value), headers={
        "User-Agent": "OCF-installer-source-reconciliation/1.0",
        "Accept": "*/*", "Cache-Control": "no-cache",
    })
    sha, size, chunks = sha256(), 0, []
    with opener.open(request, timeout=45) as response:
        safe_url(response.url)
        require(response.status == 200, "Public resource unavailable")
        stream = output.open("xb") if output is not None else None
        try:
            while block := response.read(1024 * 1024):
                size += len(block)
                require(size <= limit, "Public resource exceeds bound")
                sha.update(block)
                if stream:
                    stream.write(block)
                else:
                    chunks.append(block)
        finally:
            if stream:
                stream.close()
    return (size, sha.hexdigest()) if output is not None else b"".join(chunks)


def public_release(version, read=public_read):
    value = tag(version)
    release = json.loads(read(f"{API}/releases/tags/{value}", API_LIMIT))
    ref = json.loads(read(f"{API}/git/ref/tags/{value}", API_LIMIT))
    require(release.get("tag_name") == value and release.get("draft") is False
            and release.get("prerelease") is True and release.get("published_at")
            and type(release.get("id")) is int and release["id"] > 0,
            "Expected actual public ordinary prerelease")
    require(ref.get("ref") == f"refs/tags/{value}" and ref.get("object", {}).get("type") == "commit"
            and re.fullmatch(r"[0-9a-f]{40}", ref["object"].get("sha", "")),
            "Expected exact lightweight public release tag")
    release_records([release])
    ids = [asset.get("id") for asset in release["assets"]]
    require(all(type(v) is int and v > 0 for v in ids) and len(ids) == len(set(ids)),
            "Missing or duplicate public asset identity")
    return release, ref["object"]["sha"]


def public_identity(record):
    release, commit = record
    # Download counters can change during our readback. Identity, URLs and
    # byte attestations must not; compare every listed asset without counters.
    fields = ("id", "name", "size", "state", "browser_download_url", "digest")
    return {"commit": commit, "release": {k: release[k] for k in
            ("id", "tag_name", "html_url", "draft", "prerelease", "published_at")},
            "assets": sorted(({k: a.get(k) for k in fields} for a in release["assets"]),
                             key=lambda a: a["id"])}


def transfer(record, path, read=public_read):
    require(record["bytes"] <= PACKAGE_LIMIT, "Package exceeds download bound")
    size, sha = read(record["url"], record["bytes"], path)
    require(size == record["bytes"] and sha == record["sha256"], "Public package bytes differ")
    return sha


def checked_public_pair(release, version, slot, directory, read=public_read):
    package_name, checksum_name = names(slot, version)
    assets = {asset["name"]: asset for asset in release["assets"]}
    require(package_name in assets and checksum_name in assets, "Public package/checksum pair missing")
    p = asset_record(assets[package_name], tag(version), package_name)
    c = asset_record(assets[checksum_name], tag(version), checksum_name)
    raw = read(c["url"], min(c["bytes"], 8192))
    checked_checksum(raw, c, p)
    path = directory / package_name
    transfer(p, path, read)
    return path, {"package": p | {"id": assets[package_name]["id"]},
                  "checksum": c | {"id": assets[checksum_name]["id"]}}


def output_of(command):
    return subprocess.check_output(command, text=True).strip()


def verify_package(slot, version, path, french_payload, sdk=None):
    """Check ordinary format and exact Android package, locale and signer."""
    if slot in ABI:
        require(sdk is not None, "Android SDK required for new signed Preview APKs")
        signer = sdk / "build-tools/36.0.0/apksigner"
        analyzer = sdk / "cmdline-tools/latest/bin/apkanalyzer"
        certs = output_of([signer, "verify", "--print-certs", path])
        require(re.findall(r"Signer #\d+ certificate SHA-256 digest: ([0-9a-f]{64})", certs)
                == [SIGNER], "Unexpected Android signer")
        for field, expected in (("application-id", "org.ocfproject.ocf.preview"),
                                ("version-code", str(2000 + version)),
                                ("version-name", tag(version)[1:]), ("min-sdk", "24")):
            require(output_of([analyzer, "manifest", field, path]) == expected,
                    f"Android manifest {field} differs")
        with ZipFile(path) as apk:
            members = apk.namelist()
            require(len(members) == len(set(members)), "Duplicate APK entries")
            require({n.split("/")[1] for n in members if n.startswith("lib/") and n.endswith(".so")}
                    == {ABI[slot]}, "Android ABI differs")
            for member, expected in french_payload.items():
                require(digest(apk.read("assets/flutter_assets/" + member)) == expected,
                        "French payload changed; separate locale review required")
        return {"abi": ABI[slot], "signerSha256": SIGNER, "french_payload": french_payload}
    if slot == "linux-deb":
        for field, expected in (("Package", "ocf-preview"), ("Architecture", "amd64"),
                                ("Version", f"0.1.0~alpha.{version}-1")):
            require(output_of(["dpkg-deb", "-f", path, field]) == expected, f"DEB {field} differs")
    elif slot == "windows-zip":
        with ZipFile(path) as zip_file:
            entries = zip_file.namelist()
            matching = [n for n in entries if n.rsplit("/", 1)[-1] == "ocf_preview.exe"]
            require(len(entries) == len(set(entries)) and len(matching) == 1, "Windows ZIP shape differs")
            with zip_file.open(matching[0]) as stream:
                require(stream.read(2) == b"MZ", "Windows ZIP executable is not PE")
    elif slot == "windows-setup":
        with path.open("rb") as stream:
            require(stream.read(2) == b"MZ", "Windows setup is not PE")
    else:
        raise ValueError("Legacy personal-signing IPA needs separate capability/copy review")
    return {"format_verified": True}


def select(versions, releases, old, slots):
    require(set(slots) <= set(ORDINARY), "Legacy IPA is not automatically changed")
    require(bool(set(slots) & set(PAIR_ABI)) == set(PAIR_ABI).issubset(slots), "Select the Android pair together")
    out = dict(old)
    for slot in slots:
        options = [v for v in versions if v > old[slot] and any(
            a["name"] == names(slot, v)[0] for a in releases[v][0]["assets"])]
        if options:
            out[slot] = max(options)
    require(out["android-arm64"] == out["android-x64"], "Partial Android publication; retry when both ABIs exist")
    require(out != old, "No newer package in selected public prerelease scope")
    return out


def verify_android_receipt(release, version, pairs, read=public_read, *, armv7=False):
    name = "OCF-ANDROID-PREVIEW-UPDATE-ARMV7.json" if armv7 else "OCF-ANDROID-PREVIEW-UPDATE.json"
    abis = {"android-armv7": ABI["android-armv7"]} if armv7 else PAIR_ABI
    assets = {a["name"]: a for a in release["assets"]}
    require(name in assets, "Public Android admission receipt absent")
    record = asset_record(assets[name], tag(version), name)
    raw = read(record["url"], min(record["bytes"], API_LIMIT))
    require(len(raw) == record["bytes"] and digest(raw) == record["sha256"], "Android admission receipt differs")
    receipt = json.loads(raw)
    expected = []
    for slot, abi in abis.items():
        p = pairs[slot]["package"]
        expected.append({"file": p["name"], "package": "org.ocfproject.ocf.preview",
                         "abi": abi, "build": 2000 + version, "minimumSdk": 24,
                         "signerSha256": SIGNER, "bytes": p["bytes"], "sha256": p["sha256"]})
    require(receipt == {"schema": 1, "tag": tag(version), "assets": expected},
            "Android receipt does not attest exact public APKs")
    return record | {"id": assets[name]["id"]}


def replace_once(text, old, new):
    require(text.count(old) == 1, f"Expected exact single installer marker: {old}")
    return text.replace(old, new, 1)


def patch_copy(text, old, new, markup=False, selected=None):
    """Change only URLs/version label/install filename within the owning paragraph."""
    for slot, before in old.items():
        after = new[slot]
        if before == after or (selected is not None and slot not in selected):
            continue
        require(slot in ORDINARY and after > before, "Unreviewed or downgraded installer pin")
        old_name, old_checksum = names(slot, before)
        new_name, new_checksum = names(slot, after)
        old_url, new_url = url(before, old_name), url(after, new_name)
        require(text.count(old_url + ('"' if markup else ")")) == 1, "Missing or duplicate package link")
        pattern = r"<p(?:\s[^>]*)?>.*?</p>" if markup else r"(?s)(?:\A|(?<=\n\n)).*?(?=\n\n|\Z)"
        paragraphs = [m for m in re.finditer(pattern, text, re.S) if old_url + ('"' if markup else ")") in m[0]]
        require(len(paragraphs) == 1, "Installer paragraph not uniquely identified")
        m, = paragraphs
        para = m[0]
        # Include the delimiter so a package URL cannot match its checksum URL.
        close = '"' if markup else ")"
        para = replace_once(para, old_url + close, new_url + close)
        para = replace_once(para, url(before, old_checksum) + close, url(after, new_checksum) + close)
        if slot != "android-x64":
            para = replace_once(para, f"Alpha.{before}", f"Alpha.{after}")
        else:
            require(f"Alpha.{before}" not in para, "x64 visible label needs explicit review")
        if slot == "linux-deb":
            para = replace_once(para, "./" + old_name, "./" + new_name)
        text = text[:m.start()] + para + text[m.end():]
    return text


def staged_json(path, original, modified):
    """Fail rather than reformat an existing source file."""
    encoded = json.dumps(original, ensure_ascii=False, indent=2) + "\n"
    require(path.read_bytes() == encoded.encode("utf-8"), "Unexpected JSON source formatting")
    return (json.dumps(modified, ensure_ascii=False, indent=2) + "\n").encode()


def expected_tree(directory, expected, routes, old, new):
    before = inventory(directory)
    require(fingerprint(before) == expected, "Prior admitted artifact tree differs")
    changed = {}
    for path in routes:
        page = (directory / path).read_bytes().decode("utf-8")
        fresh = patch_copy(page, old, new, markup=True).encode()
        changed[path] = digest(fresh)
        require(changed[path] != before[path], "Installer route didn't change")
    require(inventory(directory) == before, "Prior artifact mutated")
    return fingerprint(before | changed), changed


def stage_sources(root, native_before, french_before, old, new):
    plan = json.loads((root / PLAN).read_bytes())
    require(published_floors(plan) == old, "Current localized plan and pins disagree")
    fr = json.loads((root / REHEARSAL).read_bytes())
    rollout = json.loads((root / ROLLOUT).read_bytes())
    require(fr["enabled"] is False and rollout["enabled"] is True
            and digest((root / REHEARSAL).read_bytes()) == rollout["rehearsal_plan_sha256"]
            and rollout["baseline_tree_sha256"] == fr["baseline"]["tree_sha256"]
            and rollout["candidate_tree_sha256"] == fr["candidate"]["tree_sha256"],
            "Current French admission pins disagree")
    native_hash, native_routes = expected_tree(native_before, fr["baseline"]["tree_sha256"], ROUTES, old, new)
    french_hash, french_routes = expected_tree(french_before, fr["candidate"]["tree_sha256"], ALL_ROUTES, old, new)
    candidate = deepcopy(plan)
    for sections in candidate["sections"].values():
        for section in sections:
            sections[section] = patch_copy(sections[section], old, new,
                                           selected=[k for k, v in PLATFORMS.items() if v[0] == section])
    require(published_floors(candidate) == new, "Generated localized copy disagrees")
    fr_next = deepcopy(fr)
    fr_next["baseline"]["tree_sha256"] = native_hash
    fr_next["candidate"]["tree_sha256"] = french_hash
    next_rehearsal = staged_json(root / REHEARSAL, fr, fr_next)
    rollout_next = deepcopy(rollout)
    rollout_next.update(rehearsal_plan_sha256=digest(next_rehearsal),
                        baseline_tree_sha256=native_hash, candidate_tree_sha256=french_hash)
    result = {PINS: staged_json(root / PINS, old, new),
              PLAN: staged_json(root / PLAN, plan, candidate),
              FRENCH: patch_copy((root / FRENCH).read_bytes().decode("utf-8"), old, new).encode(),
              REHEARSAL: next_rehearsal,
              ROLLOUT: staged_json(root / ROLLOUT, rollout, rollout_next)}
    return result, {"expected_native_tree_sha256": native_hash, "expected_native_route_sha256": native_routes,
                    "expected_french_tree_sha256": french_hash, "expected_french_route_sha256": french_routes}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tag", type=int, action="append", required=True, help="Exact public ordinary Alpha build number")
    p.add_argument("--platform", choices=ORDINARY, action="append")
    p.add_argument("--android-sdk", type=Path)
    p.add_argument("native_before", type=Path, help="Exact previously admitted three-locale native-apps artifact")
    p.add_argument("french_before", type=Path, help="Exact previously admitted four-locale artifact before Apple overlay")
    p.add_argument("output", type=Path, help="Fresh candidate directory outside source and artifacts")
    args = p.parse_args()
    out = args.output.resolve()
    require(not out.exists() and not any(out.is_relative_to(x.resolve()) for x in (SOURCE, args.native_before, args.french_before)),
            "Output must be fresh and independent")
    versions = sorted(set(args.tag))
    require(all(TAG.fullmatch(tag(v)) for v in versions) and len(versions) <= 10, "Invalid release scope")
    current = read_pins()
    releases = {v: public_release(v) for v in versions}
    selected = select(versions, releases, current, args.platform or ORDINARY)
    fr = json.loads((SOURCE / REHEARSAL).read_bytes())
    files, tree_receipt = stage_sources(SOURCE, args.native_before, args.french_before, current, selected)
    audit = {}
    with tempfile.TemporaryDirectory(prefix="ocf-installer-public-readback-") as scratch:
        for slot, version in selected.items():
            if version == current[slot]:
                continue
            remote, commit = releases[version]
            package, pair = checked_public_pair(remote, version, slot, Path(scratch))
            pair["verification"] = verify_package(slot, version, package, fr["source"]["payload"], args.android_sdk)
            pair.update(tag=tag(version), source=commit, release_id=remote["id"])
            audit[slot] = pair
        if set(PAIR_ABI) <= audit.keys():
            v = selected["android-arm64"]
            android_receipt = verify_android_receipt(releases[v][0], v, audit)
        else:
            android_receipt = None
        armv7_receipt = (verify_android_receipt(releases[selected["android-armv7"]][0], selected["android-armv7"],
                                                 audit, armv7=True) if "android-armv7" in audit else None)
        for v in {selected[s] for s in audit}:
            require(public_identity(public_release(v)) == public_identity(releases[v]),
                    "Public release identity changed while reading; retry")
    out.mkdir(parents=True)
    for path, raw in files.items():
        dest = out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    report = {"status": "REVIEW_ONLY_EXPECTED_TREE_NOT_DEPLOYED", "production_authorized": False,
              "browser_artifact_verified": False, "public_package_bytes_verified": True,
              "scope_tags": [tag(v) for v in versions], "previous_pins": current, "candidate_pins": selected,
              "android_pair_receipt": android_receipt, "android_armv7_receipt": armv7_receipt, "public_readback": audit,
              "source_candidates": {str(path): digest(raw) for path, raw in files.items()}, **tree_receipt}
    (out / "installer-candidate-receipt.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
