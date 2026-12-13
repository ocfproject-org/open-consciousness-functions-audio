from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from preview_pt_br_install import DRAFTS, MARKER, ROUTE_PREFIX, render
from test_es_listening_preview import preview_pages, local_target
from validate_site import validate_site


class PortugueseListeningPreviewTests(unittest.TestCase):
    def test_complete_listening_and_real_stereo_are_private(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            report = render(out, listening=True)
            self.assertEqual(report, {"locale": "pt-BR", "pages": 9, "published": False})
            pages = preview_pages(out)
            guide = pages[f"{ROUTE_PREFIX}/listening/index.html"]
            self.assertTrue({"listening-guide", "welcome-to-ocf", "stereo-test", "a-comfortable-environment",
                             "recommended-audio-settings", "device-specific-setup", "smart-play",
                             "what-if-a-smart-play-selection-doesn-t-play"} <= set(guide.ids))
            for path, info in pages.items():
                for href in info.links:
                    item = local_target(path, href)
                    if item:
                        target, fragment = item
                        self.assertIn(target, pages, (path, href))
                        if fragment:
                            self.assertIn(fragment, pages[target].ids, (path, href))
            self.assertIn("https://ocfproject.org/listening/#smart-play", guide.links)
            self.assertIn("https://ocfproject.org/glossary/", guide.links)
            self.assertIn("stereo-check/#stereo-test", guide.links)
            stereo = out / ROUTE_PREFIX / "listening/stereo-check/index.html"
            html = stereo.read_text(encoding="utf-8")
            self.assertIn(MARKER, html)
            self.assertIn("Tocar no canal esquerdo", html)
            self.assertIn("Tocar no canal direito", html)
            self.assertNotIn("<audio", html)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)
