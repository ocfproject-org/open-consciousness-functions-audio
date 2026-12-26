import importlib.util
from pathlib import Path
import tempfile
import unittest
from html.parser import HTMLParser

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('review_pages', HERE / 'build_apple_store_pages_review.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.hrefs.append(dict(attrs)['href'])

class AppleStoreReviewTests(unittest.TestCase):
    def test_all_eight_routes_and_cross_links(self):
        with tempfile.TemporaryDirectory() as base:
            output = module.build(Path(base) / 'review')
            pages = list(output.rglob('index.html'))
            self.assertEqual(len(pages), 8)
            self.assertTrue((output / 'pt-br/apple-privacy/index.html').exists())
            self.assertFalse((output / 'privacy').exists())
            for page in pages:
                text = page.read_text(encoding="utf-8")
                self.assertIn('noindex,nofollow', text)
                self.assertIn('ocf-app@ocfproject.org', text)
                links = Links()
                links.feed(text)
                for href in links.hrefs:
                    if not href.startswith(('https:', 'mailto:')):
                        self.assertTrue((page.parent / href).resolve().is_file(), href)
            with self.assertRaises(ValueError):
                module.build(output)

    def test_production_overlay_forbidden(self):
        with self.assertRaises(ValueError):
            module.build(module.ROOT / 'site')

    def test_unapproved_link_rejected(self):
        with self.assertRaises(ValueError):
            module.inline('[bad](https://unapproved.invalid)')

if __name__ == '__main__':
    unittest.main()
