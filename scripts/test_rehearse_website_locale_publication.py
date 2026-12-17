"""Exercise the exact route allowlist without opening production languages."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rehearse_website_locale_publication import (
    ORIGIN, REGISTRY, rehearse_website_locale_publication,
)
from validate_website_locale_publication import validate_website_locale_publication


class RehearsalTest(unittest.TestCase):
    def setUp(self):
        stage = TemporaryDirectory()
        self.addCleanup(stage.cleanup)
        scratch = Path(stage.name)
        self.site = scratch / "site"
        self.site.mkdir()
        self.policy = scratch / "registry.json"
        self.allowed = {"es": {"/es/start/": "/start/"}}
        plan = json.loads(REGISTRY.read_text(encoding="utf-8"))
        next(x for x in plan["locales"] if x["tag"] == "es")["status"] = "published"
        self.policy.write_text(json.dumps(plan), encoding="utf-8")
        self.page("/start/", "en-US", {"es": "/es/start/"})
        self.page("/es/start/", "es", {"en-US": "/start/"})
        self.page("/guide/", "en-US", {})

    def page(self, route, lang, links, marker=""):
        dst = self.site / route.strip("/") / "index.html"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(
            f'<html lang="{lang}"><link rel="canonical" href="{ORIGIN}{route}">'
            + "".join(f'<link rel="alternate" hreflang="{k}" href="{v}">'
                      for k, v in links.items())
            + marker + "</html>",
            encoding="utf-8",
        )

    def check(self):
        rehearse_website_locale_publication(self.site, self.allowed, self.policy)

    def test_only_exact_spanish_pair_and_english_only_page(self):
        self.check()
        with self.assertRaisesRegex(ValueError, "Draft locale appears"):
            validate_website_locale_publication(self.site)

    def test_unapproved_portuguese_and_extra_spanish_page_fail(self):
        self.page("/pt-br/start/", "pt-BR", {})
        with self.assertRaisesRegex(ValueError, "Unapproved locale"):
            self.check()
        (self.site / "pt-br/start/index.html").unlink()
        (self.site / "pt-br/start").rmdir()
        (self.site / "pt-br").rmdir()
        self.page("/es/guide/", "es", {})
        with self.assertRaisesRegex(ValueError, "Unapproved locale"):
            self.check()

    def test_missing_target_and_nonreciprocal_link_fail(self):
        (self.site / "es/start/index.html").unlink()
        with self.assertRaisesRegex(ValueError, "Missing or invalid equivalent"):
            self.check()
        self.page("/es/start/", "es", {})
        with self.assertRaisesRegex(ValueError, "reciprocal"):
            self.check()

    def test_private_marker_and_wrong_language_fail(self):
        self.page("/es/start/", "es", {"en-US": "/start/"},
                  '<main data-ocf-private-preview="es-learn">Demo</main>')
        with self.assertRaisesRegex(ValueError, "Private marker"):
            self.check()
        self.page("/es/start/", "en-US", {"en-US": "/start/"})
        with self.assertRaisesRegex(ValueError, "Wrong document language"):
            self.check()
