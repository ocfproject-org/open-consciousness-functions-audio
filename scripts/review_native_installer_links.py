"""Build a review-only per-platform installer link receipt from exact public inputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = "https://github.com/ocfproject-org/ocf-app/releases"
TAG = re.compile(r"v0\.1\.0-alpha\.([1-9][0-9]{0,8})\Z")
DIGEST = re.compile(r"sha256:([0-9a-f]{64})\Z")
LIMIT = 8192
PLATFORMS = {
    "android-arm64": ("android", "_android_arm64.apk", None),
    "android-x64": ("android", "_android_x64.apk", None),
    "android-armv7": ("android", "_android_armv7.apk", None),
    "linux-deb": ("linux", "_linux_amd64.deb", "SHA256SUMS-linux.txt"),
    "windows-setup": ("windows", "_windows-x64-setup.exe", None),
    "windows-zip": ("windows", "_windows-x64.zip", "SHA256SUMS-windows.txt"),
    "iphone-ipa": ("iphone", "-iphone-arm64-personal-signing.ipa", None),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def names(platform, version):
    _, suffix, sidecar = PLATFORMS[platform]
    prefix = "ocf-v" if platform == "iphone-ipa" else "ocf-preview_"
    package = f"{prefix}0.1.0-alpha.{version}{suffix}"
    return package, sidecar or package + ".sha256"


def published_floors(plan):
    """Every locale must agree with the current immutable direct download pins."""
    require(set(plan["sections"]) == {"en-US", "es", "pt-BR"}, "Unexpected existing locale set")
    floors = {}
    for platform, (section, suffix, _) in PLATFORMS.items():
        versions = set()
        prefix = "ocf-v" if platform == "iphone-ipa" else "ocf-preview_"
        matcher = re.compile(
            re.escape(ROOT) + r"/download/v0\.1\.0-alpha\.([1-9][0-9]*)/"
            + re.escape(prefix) + r"0\.1\.0-alpha\.\1" + re.escape(suffix) + r"\)"
        )
        for locale in plan["sections"].values():
            matches = matcher.findall(locale[section])
            require(len(matches) == 1, "Missing or duplicate existing platform link: " + platform)
            versions.add(int(matches[0]))
        require(len(versions) == 1, "Locales disagree on existing version: " + platform)
        floors[platform], = versions
    return floors


def release_records(rows):
    require(isinstance(rows, list) and len(rows) <= 500, "Expected bounded public release inventory")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and type(row.get("draft")) is bool, "Missing draft state")
        if row["draft"]:
            continue
        match = TAG.fullmatch(row.get("tag_name", ""))
        if not match:
            continue
        tag, version = match[0], int(match[1])
        require(row.get("html_url") == f"{ROOT}/tag/{tag}", "Unexpected release repository")
        require(version not in result, "Duplicate public release tag")
        assets = row.get("assets")
        require(isinstance(assets, list) and len(assets) <= 1000, "Unexpected release assets")
        by_name = {}
        for asset in assets:
            name = asset.get("name")
            require(isinstance(name, str) and name not in by_name, "Duplicate or invalid asset")
            by_name[name] = asset
        result[version] = by_name
    return result


def asset_record(asset, tag, name):
    url = f"{ROOT}/download/{tag}/{name}"
    expected = DIGEST.fullmatch(asset.get("digest") or "")
    require(asset.get("browser_download_url") == url, "Unexpected asset URL")
    require(type(asset.get("size")) is int and asset["size"] > 0 and expected, "Missing asset size or SHA-256")
    require(asset.get("state") == "uploaded", "Asset not uploaded")
    return {"url": url, "bytes": asset["size"], "sha256": expected[1], "name": name}


def checked_checksum(raw, sidecar, package):
    require(len(raw) == sidecar["bytes"] and len(raw) <= LIMIT, "Checksum size differs")
    require(sha256(raw).hexdigest() == sidecar["sha256"], "Checksum asset SHA-256 differs")
    expected = re.fullmatch(rb"([0-9a-f]{64}) [ *]" + re.escape(package["name"].encode()) + rb"\r?\n?", raw)
    require(expected and expected[1].decode() == package["sha256"], "Checksum does not attest the exact package")


def propose(rows, plan, read_checksum):
    floors = published_floors(plan)
    releases = release_records(rows)
    platforms = {}
    for platform, floor in floors.items():
        releases_with_package = [
            version for version, assets in releases.items()
            if version >= floor and names(platform, version)[0] in assets
        ]
        if not releases_with_package:
            platforms[platform] = {"status": "no-candidate-at-or-above-current-pin", "current_version": floor}
            continue
        version = max(releases_with_package)
        assets = releases[version]
        tag = f"v0.1.0-alpha.{version}"
        package_name, receipt_name = names(platform, version)
        if receipt_name not in assets:
            platforms[platform] = {"status": "candidate-missing-checksum", "current_version": floor, "candidate_version": version}
            continue
        package = asset_record(assets[package_name], tag, package_name)
        receipt = asset_record(assets[receipt_name], tag, receipt_name)
        raw = read_checksum(tag, receipt_name)
        if raw is None:
            platforms[platform] = {"status": "checksum-bytes-not-supplied", "current_version": floor, "candidate_version": version}
            continue
        checked_checksum(raw, receipt, package)
        platforms[platform] = {
            "status": "metadata-and-checksum-verified",
            "current_version": floor, "candidate_version": version, "tag": tag,
            "package": package, "checksum": receipt,
        }
    return {
        "schema": "ocf-native-installer-link-review/v1",
        "release_page_fallback": ROOT,
        "platforms": platforms,
        "production_authorized": False,
        "browser_artifact_verified": False,
        "package_bytes_verified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("existing_plan", type=Path)
    parser.add_argument("checksums", type=lambda path: Path(path).resolve())
    args = parser.parse_args()

    def read_checksum(tag, filename):
        source = args.checksums / tag / filename
        if not source.exists():
            return None
        require(source.resolve().is_relative_to(args.checksums) and not source.is_symlink()
                and source.is_file() and source.stat().st_size <= LIMIT, "Unsafe checksum path")
        return source.read_bytes()

    print(json.dumps(propose(
        json.loads(args.inventory.read_bytes()), json.loads(args.existing_plan.read_bytes()), read_checksum
    ), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
