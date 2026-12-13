from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from es_privacy_preview import compile_privacy
from preview_es_learn import DRAFT, PREVIEW_PATH, ROOT, render
from test_es_listening_preview import preview_pages, local_target
from validate_site import validate_site


class AndroidPrivacyPreviewTests(unittest.TestCase):
    def test_install_links_to_exact_complete_private_policy(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "preview"
            result = render(output, onboarding=True, stereo=True, theme=True,
                            listening=True, contribution=True, privacy=True)
            self.assertEqual(result["pages"], 17)
            self.assertTrue(result["android_privacy_guide"])
            self.assertFalse(result["published"])
            pages = preview_pages(output)
            route = f"{PREVIEW_PATH}/privacy/index.html"
            guide = pages[route]
            self.assertTrue({"information-used-on-your-device", "downloads-and-file-sharing",
                             "keeping-and-deleting-data"} <= set(guide.ids))
            install = pages[f"{PREVIEW_PATH}/native-apps/index.html"]
            self.assertIn("../privacy/", install.links)
            for page, info in pages.items():
                for href in info.links:
                    target = local_target(page, href)
                    if target is not None:
                        path, fragment = target
                        self.assertIn(path, pages, (page, href))
                        if fragment:
                            self.assertIn(fragment, pages[path].ids, (page, href))
            body = (output / route).read_text(encoding="utf-8")
            self.assertIn("ocf-app@ocfproject.org", body)
            self.assertIn("Android Health Connect", body)
            self.assertIn("dirección IP", body)
            self.assertIn("proveedor de almacenamiento en la nube", body)
            self.assertNotIn("mailto:", body)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(output)

    def test_crlf_source_matches_but_content_drift_fails(self):
        result = compile_privacy(ROOT, DRAFT)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "docs/website"
            base.mkdir(parents=True)
            english = (ROOT / "docs/website/privacy.md").read_text(encoding="utf-8")
            path = base / "privacy.md"
            path.write_bytes(english.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(compile_privacy(root, DRAFT), result)
            path.write_text(english.replace("does not read", "reads"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "English Android privacy source changed"):
                compile_privacy(root, DRAFT)
