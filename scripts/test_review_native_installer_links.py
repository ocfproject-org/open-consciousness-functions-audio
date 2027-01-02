from hashlib import sha256
import unittest

import review_native_installer_links as review


def inventory(items):
    by_version, receipts = {}, {}
    for platform, version, include_sidecar in items:
        tag = f"v0.1.0-alpha.{version}"
        package, checksum = review.names(platform, version)
        assets = by_version.setdefault(version, [])
        raw_package = b"synthetic " + package.encode()
        raw_receipt = sha256(raw_package).hexdigest().encode() + b"  " + package.encode() + b"\n"
        for name, raw in [(package, raw_package)] + ([(checksum, raw_receipt)] if include_sidecar else []):
            assets.append({
                "name": name, "size": len(raw), "state": "uploaded",
                "browser_download_url": f"{review.ROOT}/download/{tag}/{name}",
                "digest": "sha256:" + sha256(raw).hexdigest(),
            })
        if include_sidecar:
            receipts[tag, checksum] = raw_receipt
    return [
        {"draft": False, "tag_name": f"v0.1.0-alpha.{version}",
         "html_url": f"{review.ROOT}/tag/v0.1.0-alpha.{version}", "assets": assets}
        for version, assets in by_version.items()
    ], receipts


def plan():
    sections = {section: "" for section, _, _ in review.PLATFORMS.values()}
    for platform, (section, _, _) in review.PLATFORMS.items():
        version = 246 if platform == "iphone-ipa" else 247
        package, _ = review.names(platform, version)
        sections[section] += f"[Install]({review.ROOT}/download/v0.1.0-alpha.{version}/{package})"
    return {"sections": {locale: dict(sections) for locale in ("en-US", "es", "pt-BR")}}


class NativeInstallerLinks(unittest.TestCase):
    def test_sparse_releases_keep_independent_versions_and_ignore_drafts(self):
        rows, receipts = inventory([
            ("windows-setup", 247, True), ("windows-zip", 249, True),
            ("android-arm64", 247, True), ("android-x64", 247, True), ("android-armv7", 248, True),
            ("linux-deb", 248, True), ("iphone-ipa", 246, True),
            ("linux-deb", 250, True),
        ])
        rows[-1]["draft"] = True
        result = review.propose(rows, plan(), lambda *key: receipts.get(key))
        versions = {key: row["candidate_version"] for key, row in result["platforms"].items()}
        self.assertEqual(versions, {
            "android-arm64": 247, "android-x64": 247, "android-armv7": 248, "linux-deb": 248,
            "windows-setup": 247, "windows-zip": 249, "iphone-ipa": 246,
        })
        self.assertFalse(result["production_authorized"])
        self.assertFalse(result["browser_artifact_verified"])
        self.assertFalse(result["package_bytes_verified"])
        self.assertEqual(result, review.propose(list(reversed(rows)), plan(), lambda *key: receipts.get(key)))

    def test_newest_incomplete_pair_fails_closed_and_never_downgrades(self):
        rows, receipts = inventory([
            ("windows-zip", 249, True), ("windows-zip", 250, False),
            ("linux-deb", 246, True), ("windows-setup", 247, True),
        ])
        result = review.propose(rows, plan(), lambda *_: None)["platforms"]
        self.assertEqual(result["windows-zip"]["status"], "candidate-missing-checksum")
        self.assertEqual(result["linux-deb"]["status"], "no-candidate-at-or-above-current-pin")
        self.assertEqual(result["windows-setup"]["status"], "checksum-bytes-not-supplied")
        self.assertTrue(all("package" not in row for row in result.values()))

    def test_reject_wrong_repository_asset_checksum_or_duplicate(self):
        rows, receipts = inventory([("linux-deb", 249, True)])
        valid = rows[0]["html_url"]
        rows[0]["html_url"] = "https://example.invalid/" + valid
        with self.assertRaisesRegex(ValueError, "Unexpected release repository"):
            review.propose(rows, plan(), lambda *key: receipts.get(key))
        rows[0]["html_url"] = valid
        with self.assertRaisesRegex(ValueError, "Duplicate public release"):
            review.propose(rows * 2, plan(), lambda *key: receipts.get(key))
        base = rows[0]["assets"][0]["browser_download_url"]
        rows[0]["assets"][0]["browser_download_url"] = base.replace("github.com", "example.invalid")
        with self.assertRaisesRegex(ValueError, "Unexpected asset URL"):
            review.propose(rows, plan(), lambda *key: receipts.get(key))
        rows[0]["assets"][0]["browser_download_url"] = base
        with self.assertRaisesRegex(ValueError, "Checksum"):
            review.propose(rows, plan(), lambda *_: b"bad")
        key, raw = next(iter(receipts.items()))
        forged = b"0" * 64 + raw[64:]
        rows[0]["assets"][1]["digest"] = "sha256:" + sha256(forged).hexdigest()
        with self.assertRaisesRegex(ValueError, "does not attest"):
            review.propose(rows, plan(), lambda *_: forged)
