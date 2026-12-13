from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from es_contribution_preview import compile_contribution
from preview_es_learn import DRAFT, PREVIEW_PATH, ROOT, render
from test_es_listening_preview import preview_pages, local_target
from validate_site import validate_site


class ContributionPreviewTests(unittest.TestCase):
    def test_all_routes_preserve_existing_sections_and_local_links(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "preview"
            report = render(output, onboarding=True, stereo=True, theme=True, listening=True, contribution=True)
            self.assertEqual(report["pages"], 16)
            self.assertTrue(report["contribution_guide"])
            pages = preview_pages(output)
            route = f"{PREVIEW_PATH}/get-involved/index.html"
            guide = pages[route]
            ids = {"source-code", "help-improve-the-app", "suggest-a-function-improvement",
                   "help-translate", "improve-the-website", "share-ideas-for-future-listening", "feedback"}
            self.assertTrue(ids <= set(guide.ids))
            self.assertTrue(any(link.startswith("https://discord.") for link in guide.links))
            self.assertFalse(any(link.startswith("mailto:") for link in guide.links))
            self.assertIn("../native-apps/", guide.links)
            for page, info in pages.items():
                for href in info.links:
                    target = local_target(page, href)
                    if target is None:
                        continue
                    path, fragment = target
                    self.assertIn(path, pages, (page, href))
                    if fragment:
                        self.assertIn(fragment, pages[path].ids, (page, href))
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(output)

    def test_compiles_only_existing_feedback_code_and_blocks_source_drift(self):
        title, body, script = compile_contribution(ROOT, DRAFT, onboarding=True)
        self.assertEqual(title, "Participa")
        self.assertIn("Mostrar el enlace de correo", body)
        self.assertIn("replaceChildren(link)", script)
        self.assertNotIn("fetch(", script)
        self.assertNotIn("AudioContext", script)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("docs/website/get-involved.md", "site/assets/js/docs.js"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                source = (ROOT / name).read_text(encoding="utf-8")
                target.write_bytes(source.replace("\n", "\r\n").encode())
            self.assertEqual(compile_contribution(root, DRAFT, onboarding=True), (title, body, script))
            target.write_text(source.replace("link.focus()", "void link"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "English contribution source changed: client"):
                compile_contribution(root, DRAFT, onboarding=True)
