from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from knowledge_base import GUIDE_ANSWERS, visitor_data
from preview_es_learn import DATA, DRAFT, HELD, MARKER, PREVIEW_PATH, ROOT, load_projection, render
from validate_site import validate_site


class Index(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.rows = set()
        self.ids = set()
        self.assets = []
        self.feed(body)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "section" and "learn-row" in a.get("class", ""):
            self.rows.add(a["id"])
        if tag == "script":
            self.assets.append(a["src"])
        if tag == "link":
            self.assets.append(a["href"])


class LearnPreviewTests(unittest.TestCase):
    def test_complete_projection_preserves_public_identity_and_citation_input(self):
        source = visitor_data(DATA)
        data, coverage, _, _, rendering = load_projection()
        self.assertEqual(coverage, {
            "concepts": 154, "faq": 95, "practical_tips": 23,
            "miranon_levels": 50, "sources": 130,
        })
        self.assertEqual(data["source_aliases"], source["source_aliases"])
        for group in coverage:
            before, after = source[group], data[group]
            self.assertEqual([x["id"] for x in before], [x["id"] for x in after])
            for a, b in zip(before, after):
                for key in ("id", "url", "document_url", "preferred_read_url", "archive_url",
                            "source_type", "kind", "retrieval", "archive_status",
                            "number", "sources", "related", "aliases"):
                    self.assertEqual(a.get(key), b.get(key), (group, a["id"], key))
                if group == "sources":
                    self.assertEqual(a["title"], b["title"])
        pages = {route: Index(html) for route, html in rendering().items()}
        self.assertEqual(pages["learn/glossary"].rows, {x["id"] for x in source["concepts"]})
        self.assertFalse(pages["learn/glossary"].ids & HELD)
        self.assertEqual(len(pages["learn/faq"].rows), 118)
        self.assertEqual(len(pages["learn/sources"].rows), 130)
        self.assertTrue(source["source_aliases"].keys() <= pages["learn/sources"].ids)
        self.assertEqual(len(pages["learn/history/miranon"].rows), 50)

    def test_preview_rejects_source_drift_or_missing_translation(self):
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "knowledge-base.json"
            changed.write_bytes(DATA.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "English Learn source changed"):
                load_projection(changed)
            drafts = Path(tmp) / "es"
            shutil.copytree(DRAFT, drafts)
            path = drafts / "learn-faq.json"
            raw = json.loads(path.read_text(encoding="utf-8"))
            raw["translations"].pop("where-start")
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "every canonical public ID"):
                load_projection(drafts=drafts)

    def test_own_namespace_offline_assets_and_publication_guard(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "preview"
            report = render(root)
            self.assertFalse(report["published"])
            files = list(root.rglob("*.html"))
            self.assertEqual(len(files), 6)  # Five Learn routes and a preview entry.
            for file in files:
                body = file.read_text(encoding="utf-8")
                self.assertIn(MARKER, body)
                self.assertIn('lang="es"', body)
                self.assertIn("noindex, nofollow, noarchive", body)
                self.assertNotIn('rel="canonical"', body)
                for ref in Index(body).assets:
                    self.assertTrue((file.parent / ref).is_file(), (file, ref))
                    self.assertNotIn("://", ref)
            self.assertFalse(any(root.rglob("catalog.json")))
            self.assertFalse(any(root.rglob("documentation-index.json")))
            self.assertIn("Disallow: /", (root / "robots.txt").read_text())
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(root)
            relocated = Path(tmp) / "relocated"
            relocated.mkdir()
            shutil.copyfile(root / "index.html", relocated / "index.html")
            with self.assertRaisesRegex(ValueError, "preview marker"):
                validate_site(relocated)
            with self.assertRaisesRegex(ValueError, "new directory"):
                render(root)
            with self.assertRaisesRegex(ValueError, "outside the checkout"):
                render(ROOT / "must-not-exist")

    def test_audio_preview_does_not_guess_translated_recordings_or_guides(self):
        _, _, _, _, rendering = load_projection()
        pages = rendering()
        self.assertIn("https://ocfproject.org/functions/OCF-EMO-001/", pages["learn/glossary"])
        self.assertIn("Guía OCF-EMO-001", pages["learn/glossary"])
        for ident, guide in GUIDE_ANSWERS.items():
            self.assertIn(f'id="{ident}"', pages["learn/faq"])
            if guide == "smart-play":
                guide = "players-and-playback-settings"
            self.assertIn("https://ocfproject.org/listening/#" + guide, pages["learn/faq"])
        self.assertNotIn("<audio", "\n".join(pages.values()))
