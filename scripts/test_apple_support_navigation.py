"""Review-only endpoint/link tests, no media and no deploy."""
from pathlib import Path
import json
import tempfile
from html.parser import HTMLParser
from urllib.parse import urlsplit
import unittest
from unittest.mock import patch

import build_apple_store_pages_review as pages
import rehearse_apple_support_navigation as overlay


class AppleSupportNavigationTest(unittest.TestCase):
    def test_support_only_does_not_expose_policy_or_dead_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = pages.build(Path(tmp) / "review", support_only=True)
            self.assertEqual(len(list(output.rglob("index.html"))), 4)
            source = json.loads(pages.SOURCE.read_text(encoding="utf-8"))
            for locale, fields in source["locales"].items():
                page = output / pages.route(locale, "support")
                text = page.read_text(encoding="utf-8")
                self.assertIn("noindex,nofollow", text)
                self.assertIn(fields["pending"], text)
                self.assertIn("native-apps/index.html", text)
                self.assertNotIn('href="../apple-privacy/', text)
                self.assertIn("<h2>", text)
                links = []
                class Links(HTMLParser):
                    def handle_starttag(self, tag, attrs):
                        if tag == "a":
                            links.append(dict(attrs)["href"])
                Links().feed(text)
                for href in links:
                    if not urlsplit(href).scheme:
                        if href.endswith("native-apps/index.html"):
                            continue
                        self.assertTrue((page.parent / href).resolve().is_file(), href)
                self.assertFalse((output / pages.route(locale, "privacy")).exists())

    def test_exact_scope_and_no_input_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline = root / "baseline"
            for locale in pages.PREFIX:
                f = baseline / overlay.install_path(locale)
                f.parent.mkdir(parents=True)
                f.write_bytes(b"<html><article>Existing content</article></html>")
            (baseline / "unchanged.txt").write_bytes(b"untouched")
            before = overlay.inventory(baseline)
            with patch.object(overlay, "BASELINE", overlay.fingerprint(before)), patch.object(
                    overlay, "BASELINE_FILES", len(before)):
                output = root / "overlay"
                receipt = overlay.compose(baseline, output)
                self.assertEqual(len(receipt["added_review_pages"]), 4)
                self.assertEqual(len(receipt["modified_existing_files"]), 4)
                self.assertEqual(receipt["unchanged_base_files"], 1)
                self.assertFalse(receipt["production_authorized"])
                self.assertFalse(receipt["privacy_adopted"])
                self.assertEqual(overlay.inventory(baseline), before)
                for locale in pages.PREFIX:
                    data = (output / overlay.install_path(locale)).read_bytes()
                    self.assertIn(b"Existing content", data)
                    self.assertIn(b'../apple-support/index.html', data)
            with self.assertRaises(ValueError):
                overlay.compose(baseline, root / "wrong")

    def test_refuse_changed_shape_or_duplicate(self):
        for data in (b"no article", b"</article></article>", overlay.NAV_ID + b"</article>"):
            with self.assertRaises(ValueError):
                overlay.support_link(data, "Support")


if __name__ == "__main__":
    unittest.main()
