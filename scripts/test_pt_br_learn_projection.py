from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from knowledge_base import visitor_data
from preview_es_learn import DATA, HELD
from preview_pt_br_install import DRAFTS, ROUTE_PREFIX, render
from pt_br_learn_projection import compile_learn
from test_es_listening_preview import preview_pages, local_target
from validate_site import validate_site


class PortugueseLearnTests(unittest.TestCase):
    def test_complete_metadata_and_rights_boundary(self):
        data, counts, labels, _, draw = compile_learn(DATA, DRAFTS)
        self.assertEqual(sum(counts.values()), 452)
        self.assertEqual(len(draw()), 5)
        self.assertIn("Ative", labels["preview.cue-guidance"])
        original = visitor_data(DATA)
        for group in counts:
            self.assertEqual([r["id"] for r in data[group]], [r["id"] for r in original[group]])
            for before, after in zip(original[group], data[group]):
                for key in ("number", "sources", "url", "document_url", "archive_url", "related", "kind", "aliases"):
                    self.assertEqual(before.get(key), after.get(key), (group, before["id"], key))
        self.assertFalse(HELD & {r["id"] for r in data["concepts"]})

    def test_complete_private_routes_preserve_english_player_handoff(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            report = render(out, listening=True, learn=True)
            self.assertEqual(report["pages"], 14)
            self.assertEqual(sum(report["learn_records"].values()), 452)
            pages = preview_pages(out)
            self.assertIn("https://ocfproject.org/listening/#smart-play", pages[f"{ROUTE_PREFIX}/listening/index.html"].links)
            self.assertFalse(HELD & set(pages[f"{ROUTE_PREFIX}/learn/glossary/index.html"].ids))
            for page, info in pages.items():
                for href in info.links:
                    item = local_target(page, href)
                    if item:
                        target, fragment = item
                        self.assertIn(target, pages, (page, href))
                        if fragment:
                            self.assertIn(fragment, pages[target].ids, (page, href))
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)
