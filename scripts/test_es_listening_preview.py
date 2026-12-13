from html.parser import HTMLParser
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import urljoin, urlsplit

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


def preview_pages(output):
    # Compare URL paths, not OS aliases for the runner's temporary directory.
    return {page.relative_to(output).as_posix(): LocalLinks(page)
            for page in output.rglob("*.html")}


def local_target(page, href):
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc:
        return None
    path = urlsplit(urljoin("/" + page, href)).path.lstrip("/")
    if path.endswith("/") or not path:
        path += "index.html"
    return path, parsed.fragment


class ListeningGuidePreviewTests(unittest.TestCase):
    def test_complete_guide_links_device_help_and_legacy_fragments(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            report = render(out, onboarding=True, stereo=True, theme=True, listening=True)
            self.assertEqual(report["pages"], 15)
            self.assertTrue(report["listening_guide"])
            self.assertFalse(report["published"])
            pages = preview_pages(out)
            guide = f"{PREVIEW_PATH}/listening/index.html"
            self.assertEqual(len(set(pages[guide].ids)), len(pages[guide].ids))
            self.assertTrue(set(LEGACY_ANCHORS.values()) <= set(pages[guide].ids))
            for page, info in pages.items():
                for href in info.links:
                    target = local_target(page, href)
                    if target is None:
                        continue
                    path, fragment = target
                    self.assertIn(path, pages, (page, href))
                    if fragment:
                        self.assertIn(fragment, pages[path].ids, (page, href))
            self.assertIn("https://ocfproject.org/listening/#smart-play", pages[guide].links)
            self.assertNotIn("<audio", (out / guide).read_text(encoding="utf-8"))
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)

    def test_local_targets_use_relative_url_identity_even_under_a_directory_alias(self):
        page = f"{PREVIEW_PATH}/listening/index.html"
        target = f"{PREVIEW_PATH}/learn/faq/index.html"
        self.assertEqual(local_target(page, "../learn/faq/#example"), (target, "example"))
        self.assertEqual(local_target(page, "#local"), (page, "local"))
        self.assertIsNone(local_target(page, "https://ocfproject.org/listening/"))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            actual = root / "runner-directory"
            for rel, text in ((page, '<a href="../learn/faq/#example">Prueba</a>'),
                              (target, '<h2 id="example">Ejemplo</h2>')):
                output = actual / rel
                output.parent.mkdir(parents=True)
                output.write_text(text, encoding="utf-8")
            alias = root / "RUNNER~1"
            try:
                alias.symlink_to(actual, target_is_directory=True)
            except (NotImplementedError, OSError):
                self.skipTest("directory symlinks unavailable; relative URL assertions passed")
            self.assertNotEqual(alias.resolve(), alias)
            pages = preview_pages(alias)
            self.assertEqual(set(pages), set(preview_pages(actual)))
            key, fragment = local_target(page, pages[page].links[0])
            self.assertIn(fragment, pages[key].ids)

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
