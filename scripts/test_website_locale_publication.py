"""Check the generated Pages locale gate without depending on the live site."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from validate_website_locale_publication import validate_website_locale_publication


class WebsiteLocalePublicationTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.site = Path(temp.name)
        self.sitemap = self.site / "sitemap.xml"

    def test_english_baseline_and_raw_transcript_links_stay_available(self):
        (self.site / "index.html").write_text(
            '<link rel="alternate" hreflang="en-US" href="/">'
            '<a href="/transcripts/asset-demo.txt" hreflang="es">Transcript</a>',
            encoding="utf-8",
        )
        self.sitemap.write_text("<urlset><url><loc>https://ocfproject.org/</loc></url></urlset>")
        validate_website_locale_publication(self.site)

    def test_no_routes_and_no_alternates_for_unreviewed_languages(self):
        (self.site / "pt-PT").mkdir()
        with self.assertRaisesRegex(ValueError, "Draft locale appears"):
            validate_website_locale_publication(self.site)
        (self.site / "pt-PT").rmdir()
        (self.site / "index.html").write_text(
            '<link rel="alternate" hreflang="es-MX" href="/es-MX/">'
        )
        with self.assertRaisesRegex(ValueError, "Unapproved website alternate"):
            validate_website_locale_publication(self.site)
        (self.site / "index.html").write_text("")
        self.sitemap.write_text("<urlset><url><loc>https://ocfproject.org/es/</loc></url></urlset>")
        with self.assertRaisesRegex(ValueError, "Sitemap exposes draft locale"):
            validate_website_locale_publication(self.site)

    def test_wrongly_labeled_english_alternates_and_encoded_paths_fail(self):
        self.sitemap.write_text(
            '<urlset xmlns:xhtml="http://www.w3.org/1999/xhtml"><url>'
            '<loc>https://ocfproject.org/</loc><xhtml:link rel="alternate" '
            'hreflang="en-US" href="https://ocfproject.org/%65s/"/></url></urlset>'
        )
        with self.assertRaisesRegex(ValueError, "alternate resolves"):
            validate_website_locale_publication(self.site)

    def test_mislabeled_relative_alternate_cannot_hide_its_draft_route(self):
        folder = self.site / "functions"
        folder.mkdir()
        (folder / "index.html").write_text(
            '<link rel="alternate" hreflang="en-US" href="../ES-mx/">'
        )
        with self.assertRaisesRegex(ValueError, "alternate resolves"):
            validate_website_locale_publication(self.site)


    def test_private_preview_route_and_marker_never_publish(self):
        preview = self.site / "__locale-preview"
        preview.mkdir()
        with self.assertRaisesRegex(ValueError, "Draft locale appears"):
            validate_website_locale_publication(self.site)
        preview.rmdir()
        (self.site / "index.html").write_text(
            '<meta name="ocf-private-locale-preview" content="draft">', encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "Private locale preview"):
            validate_website_locale_publication(self.site)
        (self.site / "index.html").write_text(
            '<link rel="alternate" hreflang="en-US" href="/__locale-preview/">', encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "alternate resolves"):
            validate_website_locale_publication(self.site)
