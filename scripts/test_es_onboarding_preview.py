import re
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from es_onboarding_preview import ROUTES, install_messages, load_onboarding
from preview_es_learn import DRAFT, MARKER, PREVIEW_PATH, ROOT, render, require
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
            versions = {"android": 245, "linux": 245, "windows": 245, "iphone": 245}
            self.assertIn("La descarga para Windows no incluye Eyes Open.", page)
            self.assertIn("Si usas SideStore", page)
            self.assertNotIn("Las descargas para Linux y Windows", page)
            for version in set(versions.values()):
                self.assertEqual(page.count(f"Alpha.{version}"), list(versions.values()).count(version))
            for name, version in versions.items():
                checksums = {
                    "android": f"ocf-preview_0.1.0-alpha.{version}_android_arm64-x64.apk.sha256",
                    "iphone": f"ocf-v0.1.0-alpha.{version}-iphone-arm64-personal-signing.ipa.sha256",
                    "linux": "SHA256SUMS-linux.txt", "windows": "SHA256SUMS-windows.txt",
                }
                self.assertIn(f"/v0.1.0-alpha.{version}/{checksums[name]}", page)
            self.assertIn("windows-x64-setup.exe.sha256", page)
            for marker in ("android_arm64-x64.apk", "linux_amd64.deb", "_windows-x64.zip",
                           "arm64-personal-signing.ipa", "personal-signing.ipa.sha256", "windows-x64-setup.exe.sha256",
                           "No desinstales primero", "OCF Preview", "play.google.com/apps/testing",
                           "id=\"keep-your-data-when-updating\""):
                self.assertIn(marker, install)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(output)

    def test_shared_install_contract_rejects_cross_platform_token_swaps(self):
        english = (ROOT / "docs/website/native-apps.md").read_text(encoding="utf-8")
        # Use distinct pins to detect crossed visible version labels as well as URLs.
        mixed = english
        for platform, original_section in enumerate(
            ("## Android", "## Linux", "## Windows", "## iPhone and iPad"), start=301
        ):
            before, heading, rest = mixed.partition(original_section + "\n")
            section, next_heading, after = rest.partition("\n## ")
            self.assertTrue(heading)
            section = re.sub(r"(?<=alpha\.)\d+|(?<=Alpha\.)\d+", str(platform), section)
            mixed = before + heading + section + next_heading + after
        for locale in ("es", "pt-BR"):
            draft = (ROOT / "docs/localization/drafts" / locale / "native-apps.md").read_text(
                encoding="utf-8"
            )
            for source in (english, mixed):
                install_messages(source, draft, require)
                for first, second in (
                    ("link:android-apk", "link:apple-ipa"),
                    ("link:android-sha", "link:apple-sha"),
                ):
                    with self.subTest(locale=locale, first=first):
                        wrong = draft.replace("{{" + first + "}}", "{{swap}}").replace(
                            "{{" + second + "}}", "{{" + first + "}}"
                        ).replace("{{swap}}", "{{" + second + "}}")
                        with self.assertRaisesRegex(ValueError, "changed under Android"):
                            install_messages(source, wrong, require)
            wrong = draft.replace("{{version:android}}", "{{swap}}").replace(
                "{{version:apple}}", "{{version:android}}"
            ).replace("{{swap}}", "{{version:apple}}")
            with self.assertRaisesRegex(ValueError, "changed under Android"):
                install_messages(mixed, wrong, require)
            wrong = draft.replace("`{{linux-command}}`", "") + "\n`{{linux-command}}`\n"
            with self.assertRaisesRegex(ValueError, "changed under Linux"):
                install_messages(mixed, wrong, require)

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
