from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from es_contribution_preview import compile_contribution
from preview_pt_br_install import DRAFTS, ROOT, ROUTE_PREFIX, render
from test_es_listening_preview import local_target, preview_pages
from validate_site import validate_site


class PortugueseContributionPreviewTests(unittest.TestCase):
    def test_private_contribution_has_all_sections_and_valid_navigation(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "preview"
            self.assertEqual(render(output, listening=True, learn=True, contribution=True), {
                "locale": "pt-BR", "published": False, "pages": 15, "learn_records": {"concepts": 154, "faq": 95, "practical_tips": 23,
                                  "sources": 130, "miranon_levels": 50},
                "contribution_guide": True,
            })
            pages = preview_pages(output)
            route = f"{ROUTE_PREFIX}/get-involved/index.html"
            guide = pages[route]
            self.assertTrue({"source-code", "help-improve-the-app", "suggest-a-function-improvement",
                             "help-translate", "improve-the-website",
                             "share-ideas-for-future-listening", "feedback"} <= set(guide.ids))
            self.assertIn("../native-apps/", guide.links)
            self.assertFalse(any(link.startswith("mailto:") for link in guide.links))
            for href in guide.links:
                target = local_target(route, href)
                if target:
                    path, fragment = target
                    self.assertIn(path, pages)
                    if fragment:
                        self.assertIn(fragment, pages[path].ids)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(output)

    def test_uses_real_opt_in_site_handler_without_background_network(self):
        title, body, js = compile_contribution(ROOT, DRAFTS, onboarding=True, portuguese=True)
        self.assertEqual(title, "Participe")
        self.assertIn("Mostrar link de e-mail", body)
        self.assertIn("replaceChildren(link)", js)
        self.assertNotIn("fetch(", js)
