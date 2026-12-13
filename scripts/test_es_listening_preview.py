from html.parser import HTMLParser
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import urlsplit

from es_listening_preview import LEGACY_ANCHORS, compile_listening
from preview_es_learn import DRAFT, PREVIEW_PATH, ROOT, render
from validate_site import validate_site


class LocalLinks(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links = [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])


class ListeningGuidePreviewTests(unittest.TestCase):
    def test_complete_guide_links_device_help_and_legacy_fragments(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            report = render(out, onboarding=True, stereo=True, theme=True, listening=True)
            self.assertEqual(report["pages"], 15)
            self.assertTrue(report["listening_guide"])
            self.assertFalse(report["published"])
            pages = {p: LocalLinks(p) for p in out.rglob("*.html")}
            guide = out / PREVIEW_PATH / "listening/index.html"
            self.assertEqual(len(set(pages[guide].ids)), len(pages[guide].ids))
            self.assertTrue(set(LEGACY_ANCHORS.values()) <= set(pages[guide].ids))
            for page, info in pages.items():
                for href in info.links:
                    parsed = urlsplit(href)
                    if parsed.scheme or parsed.netloc:
                        continue
                    resolved = (page.parent / parsed.path / "index.html").resolve() if parsed.path else page
                    self.assertIn(resolved, pages, (page, href))
                    if parsed.fragment:
                        self.assertIn(parsed.fragment, pages[resolved].ids, (page, href))
            self.assertIn("https://ocfproject.org/listening/#smart-play", pages[guide].links)
            self.assertNotIn("<audio", guide.read_text(encoding="utf-8"))
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)

    def test_source_drift_rejects_even_when_spanish_text_is_unchanged(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("site/source.json", "docs/website/smart-play.md"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            help_source = root / "docs/website/smart-play.md"
            source = help_source.read_text(encoding="utf-8")
            help_source.write_bytes(source.replace("\n", "\r\n").encode())
            compile_listening(root, DRAFT, {})
            help_source.write_text(source + "\nChanged content.", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "English Listening Guide supplement changed"):
                compile_listening(root, DRAFT, {})
