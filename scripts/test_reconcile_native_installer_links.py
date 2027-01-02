from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import reconcile_native_installer_links as reconcile
from build_public_site import render_markdown
from native_apps_download_overlay import new_links, read_plan
from review_native_installer_links import published_floors


class ReconcileNativeInstallerLinks(unittest.TestCase):
    def setUp(self):
        self.old = reconcile.read_pins()
        high = max(self.old[s] for s in reconcile.ORDINARY)
        self.new = self.old | {"android-arm64": high + 2, "android-x64": high + 2,
                               "android-armv7": high + 4, "linux-deb": high + 1, "windows-setup": high + 8, "windows-zip": high + 3}
        self.plan = read_plan(reconcile.SOURCE / reconcile.PLAN)

    def test_exact_source_copy_and_sparse_slots(self):
        plan = deepcopy(self.plan)
        for lang, sections in plan["sections"].items():
            for section, source in sections.items():
                selected = [slot for slot, fields in reconcile.PLATFORMS.items() if fields[0] == section]
                sections[section] = reconcile.patch_copy(source, self.old, self.new, selected=selected)
                old_html = render_markdown(source)
                new_html = reconcile.patch_copy(old_html, self.old, self.new, markup=True, selected=selected)
                self.assertEqual(new_html, render_markdown(sections[section]), (lang, section))
        self.assertEqual(published_floors(plan), self.new)
        for locale in plan["sections"]:
            self.assertEqual(plan["sections"][locale]["iphone"], self.plan["sections"][locale]["iphone"])
        fr = (reconcile.SOURCE / reconcile.FRENCH).read_text(encoding="utf-8")
        updated = reconcile.patch_copy(fr, self.old, self.new)
        self.assertIn(f"Alpha.{self.new['linux-deb']}, Ubuntu", updated)
        self.assertIn(f"Alpha.{self.new['windows-setup']}, Windows", updated)
        self.assertIn(f"Alpha.{self.new['windows-zip']}, Windows", updated)
        self.assertIn("Alpha.246", updated)
        self.assertEqual(reconcile.patch_copy(render_markdown(fr), self.old, self.new, markup=True),
                         render_markdown(updated))

    def test_hierarchy_and_unexpected_edition_fail_closed(self):
        source = self.plan["sections"]["en-US"]["linux"]
        with self.assertRaisesRegex(ValueError, "duplicate package"):
            reconcile.patch_copy(source + "\n\n" + source, self.old, self.new, selected=["linux-deb"])
        with self.assertRaisesRegex(ValueError, "single installer marker"):
            reconcile.patch_copy(source.replace(f"Alpha.{self.old['linux-deb']}", "Unknown"), self.old, self.new, selected=["linux-deb"])
        with self.assertRaisesRegex(ValueError, "downgraded"):
            reconcile.patch_copy(source, self.old, self.old | {"linux-deb": self.old["linux-deb"] - 1}, selected=["linux-deb"])
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            reconcile.patch_copy(self.plan["sections"]["en-US"]["iphone"], self.old,
                                 self.old | {"iphone-ipa": 332}, selected=["iphone-ipa"])

    def test_selection_atomic_android_and_explicit_sparse_platforms(self):
        def record(v, *slots):
            return ({"assets": [{"name": reconcile.names(slot, v)[0]} for slot in slots]}, "a" * 40)
        a = max(self.old[s] for s in reconcile.ORDINARY) + 1
        b, c = a + 1, a + 2
        releases = {a: record(a, "android-arm64", "windows-zip"),
                    b: record(b, "linux-deb"), c: record(c, "android-arm64", "android-x64")}
        self.assertEqual(reconcile.select([a, b], releases, self.old, ["linux-deb", "windows-zip"]),
                         self.old | {"linux-deb": b, "windows-zip": a})
        with self.assertRaisesRegex(ValueError, "Select the Android pair"):
            reconcile.select([a], releases, self.old, ["android-arm64"])
        with self.assertRaisesRegex(ValueError, "Partial Android"):
            reconcile.select([a], releases, self.old, list(reconcile.PAIR_ABI))
        self.assertEqual(reconcile.select([a, c], releases, self.old, list(reconcile.PAIR_ABI)),
                         self.old | {"android-arm64": c, "android-x64": c})

    def test_independent_armv7_selection_and_exact_separate_receipt(self):
        slot = "android-armv7"
        version = max(self.old.values()) + 1
        apk, _ = reconcile.names(slot, version)
        release = {"assets": [{"name": apk}]}
        self.assertEqual(reconcile.select([version], {version: (release, "a" * 40)}, self.old, [slot]),
                         self.old | {slot: version})
        package = {"name": apk, "bytes": 123, "sha256": "b" * 64}
        name = "OCF-ANDROID-PREVIEW-UPDATE-ARMV7.json"
        expected = {"schema": 1, "tag": reconcile.tag(version), "assets": [{
            "file": apk, "package": "org.ocfproject.ocf.preview", "abi": "armeabi-v7a",
            "build": 2000 + version, "minimumSdk": 24, "signerSha256": reconcile.SIGNER,
            "bytes": 123, "sha256": "b" * 64,
        }]}
        def fixture(value):
            raw = json.dumps(value).encode()
            return {"assets": [{"name": name, "id": 1, "size": len(raw), "state": "uploaded",
                "digest": "sha256:" + sha256(raw).hexdigest(),
                "browser_download_url": reconcile.url(version, name)}]}, raw
        record, raw = fixture(expected)
        result = reconcile.verify_android_receipt(record, version, {slot: {"package": package}},
                                                   lambda *_: raw, armv7=True)
        self.assertEqual(result["name"], name)
        self.assertEqual(result["id"], 1)
        with self.assertRaisesRegex(ValueError, "receipt absent"):
            reconcile.verify_android_receipt(record, version, {}, lambda *_: raw)
        expected["assets"][0]["abi"] = "arm64-v8a"
        record, raw = fixture(expected)
        with self.assertRaisesRegex(ValueError, "does not attest"):
            reconcile.verify_android_receipt(record, version, {slot: {"package": package}},
                                               lambda *_: raw, armv7=True)

    def test_public_pair_receipt_and_full_package_bytes(self):
        slot, v = "linux-deb", 332
        pkg, chk = reconcile.names(slot, v)
        payload = b"synthetic-package-content"
        checksum = (sha256(payload).hexdigest() + "  " + pkg + "\n").encode()
        assets = [
            {"id": i, "name": name, "size": len(raw), "state": "uploaded", "digest": "sha256:" + sha256(raw).hexdigest(),
             "browser_download_url": reconcile.url(v, name)}
            for i, (name, raw) in enumerate(((pkg, payload), (chk, checksum)), 1)
        ]
        def read(url, limit, dest=None):
            raw = {reconcile.url(v, pkg): payload, reconcile.url(v, chk): checksum}[url]
            self.assertLessEqual(len(raw), limit)
            if dest:
                dest.write_bytes(raw)
                return len(raw), sha256(raw).hexdigest()
            return raw
        with TemporaryDirectory() as directory:
            path, receipt = reconcile.checked_public_pair({"assets": assets}, v, slot, Path(directory), read)
            self.assertEqual(path.read_bytes(), payload)
            self.assertEqual(receipt["package"]["sha256"], sha256(payload).hexdigest())
            def forged(url, limit, dest=None):
                if dest:
                    return len(payload), "0" * 64
                return read(url, limit)
            with self.assertRaisesRegex(ValueError, "Public package bytes differ"):
                reconcile.checked_public_pair({"assets": assets}, v, slot, Path(directory), forged)
        with TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "pair missing"):
                reconcile.checked_public_pair({"assets": assets[:1]}, v, slot, Path(directory), read)

    def test_independent_expected_tree_and_preservation(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for route in reconcile.ALL_ROUTES:
                path = root / route
                path.parent.mkdir(parents=True, exist_ok=True)
                if route.startswith("fr/"):
                    page = render_markdown((reconcile.SOURCE / reconcile.FRENCH).read_text(encoding="utf-8"))
                else:
                    locale = {"native-apps/index.html": "en-US", "es/native-apps/index.html": "es",
                              "pt-br/native-apps/index.html": "pt-BR"}[route]
                    page = render_markdown("\n\n".join(self.plan["sections"][locale].values()))
                path.write_bytes(("<header>untouched</header>" + page + "<footer>untouched</footer>").encode("utf-8"))
            (root / "proof.json").write_text("unchanged")
            before = reconcile.inventory(root)
            tree, routes = reconcile.expected_tree(root, reconcile.fingerprint(before), reconcile.ALL_ROUTES,
                                                    self.old, self.new)
            self.assertEqual(reconcile.inventory(root), before)
            self.assertEqual(tree, reconcile.fingerprint(before | routes))
            self.assertEqual(set(routes), set(reconcile.ALL_ROUTES))
            with self.assertRaisesRegex(ValueError, "Prior admitted"):
                reconcile.expected_tree(root, "0" * 64, reconcile.ALL_ROUTES, self.old, self.new)
            self.assertEqual(reconcile.inventory(root), before)

    def test_complete_staged_source_candidate_does_not_mutate_inputs(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source, native, french = (root / n for n in ("source", "native", "french"))
            for rel in (reconcile.PINS, reconcile.PLAN, reconcile.FRENCH, reconcile.REHEARSAL, reconcile.ROLLOUT):
                dest = source / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((reconcile.SOURCE / rel).read_bytes())
            for tree, routes in ((native, reconcile.ROUTES), (french, reconcile.ALL_ROUTES)):
                for route in routes:
                    page = tree / route
                    page.parent.mkdir(parents=True, exist_ok=True)
                    if route.startswith("fr/"):
                        copy = (source / reconcile.FRENCH).read_text(encoding="utf-8")
                    else:
                        locale = {"native-apps/index.html": "en-US", "es/native-apps/index.html": "es",
                                  "pt-br/native-apps/index.html": "pt-BR"}[route]
                        copy = "\n\n".join(self.plan["sections"][locale].values())
                    page.write_bytes(render_markdown(copy).encode("utf-8"))
                (tree / "unchanged.txt").write_text("unchanged")
            fr = json.loads((source / reconcile.REHEARSAL).read_bytes())
            fr["baseline"]["tree_sha256"] = reconcile.fingerprint(reconcile.inventory(native))
            fr["candidate"]["tree_sha256"] = reconcile.fingerprint(reconcile.inventory(french))
            raw_fr = (json.dumps(fr, ensure_ascii=False, indent=2) + "\n").encode()
            (source / reconcile.REHEARSAL).write_bytes(raw_fr)
            rollout = json.loads((source / reconcile.ROLLOUT).read_bytes())
            rollout.update(rehearsal_plan_sha256=sha256(raw_fr).hexdigest(),
                           baseline_tree_sha256=fr["baseline"]["tree_sha256"],
                           candidate_tree_sha256=fr["candidate"]["tree_sha256"])
            (source / reconcile.ROLLOUT).write_bytes((json.dumps(rollout, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
            initial = {path: reconcile.inventory(path) for path in (source, native, french)}
            files, receipt = reconcile.stage_sources(source, native, french, self.old, self.new)
            self.assertEqual(set(files), {reconcile.PINS, reconcile.PLAN, reconcile.FRENCH,
                                          reconcile.REHEARSAL, reconcile.ROLLOUT})
            for path, old in initial.items():
                self.assertEqual(reconcile.inventory(path), old)
            new_fr = json.loads(files[reconcile.REHEARSAL])
            new_rollout = json.loads(files[reconcile.ROLLOUT])
            self.assertEqual(new_fr["source"], fr["source"])
            self.assertEqual(new_rollout["rehearsal_plan_sha256"], sha256(files[reconcile.REHEARSAL]).hexdigest())
            self.assertEqual(new_rollout["candidate_tree_sha256"], receipt["expected_french_tree_sha256"])
            self.assertEqual(new_rollout["baseline_tree_sha256"], receipt["expected_native_tree_sha256"])
            self.assertTrue(new_rollout["enabled"])
            self.assertEqual(published_floors(json.loads(files[reconcile.PLAN])), self.new)

    def test_public_release_and_redirect_identity(self):
        version = 332
        value = reconcile.tag(version)
        release = {"id": 3, "tag_name": value, "draft": False, "prerelease": True,
                   "published_at": "2026-12-27T14:00:00Z", "html_url": reconcile.ROOT + "/tag/" + value,
                   "assets": []}
        ref = {"ref": "refs/tags/" + value, "object": {"type": "commit", "sha": "b" * 40}}
        def get(url, _):
            return json.dumps(ref if "/git/ref/" in url else release).encode()
        actual = reconcile.public_release(version, get)
        self.assertEqual(actual[1], "b" * 40)
        release["download_count"] = 100
        self.assertEqual(reconcile.public_identity(actual), reconcile.public_identity((release, "b" * 40)))
        release["prerelease"] = False
        with self.assertRaisesRegex(ValueError, "public ordinary prerelease"):
            reconcile.public_release(version, get)
        for url in ("http://github.com/file", "https://github.com.evil.invalid/file", "https://x:password@github.com/file"):
            with self.assertRaises(ValueError):
                reconcile.safe_url(url)

    def test_current_admission_pins_do_not_change_output(self):
        self.assertEqual(published_floors(self.plan), self.old)
        self.assertEqual(len(sum(new_links().values(), [])), 16)
        self.assertEqual(self.old["iphone-ipa"], 246)
