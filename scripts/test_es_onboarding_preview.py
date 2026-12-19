from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from es_onboarding_preview import ROUTES, load_onboarding
from preview_es_learn import DRAFT, MARKER, PREVIEW_PATH, ROOT, render
from validate_site import validate_site


class OnboardingPreviewTests(unittest.TestCase):
    def test_all_routes_share_namespace_and_preserve_current_install_contract(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "preview"
            self.assertEqual(render(output, onboarding=True)["pages"], 13)
            self.assertEqual(len(list(output.rglob("*.html"))), 14)
            directory = output / PREVIEW_PATH
            for route in ROUTES:
                html = (directory / route / "index.html").read_text(encoding="utf-8")
                self.assertIn(MARKER, html)
                self.assertIn("Navegación principal", html)
                self.assertIn('href="#main"', html)
                self.assertNotIn("<audio", html)
                self.assertNotIn("{{", html)
                self.assertNotIn('rel="canonical"', html)
            install = (directory / "native-apps/index.html").read_text(encoding="utf-8")
            page = install
            versions = {"android": 225, "linux": 225, "windows": 225, "iphone": 225}
            for version in set(versions.values()):
                self.assertEqual(page.count(f"Alpha.{version}"), list(versions.values()).count(version))
            for name, version in versions.items():
                self.assertIn(f"/v0.1.0-alpha.{version}/SHA256SUMS-{name}.txt", page)
            for marker in ("android_arm64.apk", "linux_amd64.deb", "_windows-x64.zip",
                           "arm64_personal-signing.ipa", "SHA256SUMS-iphone.txt",
                           "No desinstales primero", "OCF Preview", "play.google.com/apps/testing",
                           "id=\"keep-your-data-when-updating\""):
                self.assertIn(marker, install)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(output)

    def test_source_drift_and_draft_link_drift_are_blocked(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "docs/website", root / "docs/website")
            drafts = root / "drafts"
            shutil.copytree(DRAFT, drafts)
            english = root / "docs/website/native-apps.md"
            previous = english.read_bytes()
            english.write_bytes(previous + b"Data changed\n")
            with self.assertRaisesRegex(ValueError, "English onboarding source changed: native-apps"):
                load_onboarding(root, drafts)
            english.write_bytes(previous.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
            self.assertEqual(len(load_onboarding(root, drafts)[0]), 8)
            spanish = drafts / "start-here.md"
            spanish.write_text(spanish.read_text(encoding="utf-8").replace("../how-it-works/", "../wrong/"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Spanish article links changed: start-here"):
                load_onboarding(root, drafts)
