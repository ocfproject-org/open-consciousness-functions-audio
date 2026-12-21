from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from preview_pt_br_install import DRAFTS, MARKER, ROOT, ROUTE_PREFIX, ROUTES, docs_projection, render
from test_es_listening_preview import preview_pages, local_target
from validate_site import validate_site


class PortugueseInstallPreviewTests(unittest.TestCase):
    def test_full_policy_install_and_platform_output_is_private(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            self.assertEqual(render(out), {"locale": "pt-BR", "pages": 7, "published": False})
            pages = preview_pages(out)
            self.assertEqual(len(pages), 8)
            install = pages[f"{ROUTE_PREFIX}/native-apps/index.html"]
            page = (out / ROUTE_PREFIX / "native-apps/index.html").read_text(encoding="utf-8")
            versions = {"android": 245, "linux": 245, "windows": 245, "iphone": 245}
            self.assertIn("O download para Windows não inclui o Eyes Open.", page)
            self.assertIn("Se você usar o SideStore", page)
            self.assertNotIn("Os downloads para Linux e Windows", page)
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
            self.assertIn("../privacy/", install.links)
            self.assertIn("https://ocfproject.org/functions/", install.links)
            self.assertTrue({"download-directly-from-github", "keep-your-data-when-updating"} <= set(install.ids))
            for route in ROUTES:
                item = out / ROUTE_PREFIX / route / "index.html"
                self.assertIn(MARKER, item.read_text(encoding="utf-8"))
            for page, info in pages.items():
                for href in info.links:
                    item = local_target(page, href)
                    if item is None:
                        continue
                    path, fragment = item
                    self.assertIn(path, pages, (page, href))
                    if fragment:
                        self.assertIn(fragment, pages[path].ids, (page, href))
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)
            relocated = Path(tmp) / "relocated"
            relocated.mkdir()
            shutil.copyfile(out / ROUTE_PREFIX / "native-apps/index.html", relocated / "index.html")
            with self.assertRaisesRegex(ValueError, "preview marker"):
                validate_site(relocated)

    def test_links_and_source_drift_are_preserved(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "docs/website", root / "docs/website")
            path = root / "docs/website/native-apps.md"
            original = path.read_text(encoding="utf-8")
            path.write_bytes(original.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(docs_projection(root, DRAFTS), docs_projection())
            path.write_text(original.replace("Win", "TestWin", 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "English Install or device source changed"):
                docs_projection(root, DRAFTS)
