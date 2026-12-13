"""The locale scaffold stays internal until a separate publication change."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "docs" / "localization" / "website-locales.json"
TAG = re.compile(r"^[a-z]{2}(?:-[A-Z][a-z]{3})?(?:-[A-Z]{2})?$")
PLANNED = {"ar", "bn", "es", "fr", "hi", "id", "pt-BR", "ru", "ur", "zh-Hans"}


class WebsiteLocaleRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))

    def test_source_fallback_inventory_and_priorities(self):
        registry = self.registry
        self.assertEqual(
            set(registry), {"schemaVersion", "sourceLocale", "translationPriority", "locales"}
        )
        self.assertEqual(registry["schemaVersion"], 1)
        self.assertEqual(registry["sourceLocale"], "en-US")
        self.assertEqual(registry["translationPriority"], ["es", "pt-BR"])
        rows = registry["locales"]
        tags = [row["tag"] for row in rows]
        self.assertEqual(len(tags), 11)
        self.assertEqual(len({tag.casefold() for tag in tags}), len(tags))
        self.assertEqual(set(tags), PLANNED | {"en-US"})
        for row in rows:
            with self.subTest(tag=row["tag"]):
                self.assertEqual(set(row), {"tag", "language", "direction", "status", "fallback"})
                self.assertRegex(row["tag"], TAG)
                self.assertTrue(row["language"].strip())
                self.assertEqual(
                    row["direction"], "rtl" if row["tag"] in {"ar", "ur"} else "ltr"
                )
                source = row["tag"] == registry["sourceLocale"]
                self.assertEqual(row["fallback"], None if source else "en-US")
                self.assertEqual(row["status"], "source" if source else "planned")
        self.assertIn("neutral", rows[tags.index("es")]["language"])
        self.assertIn("Brazil", rows[tags.index("pt-BR")]["language"])

    def test_scaffold_is_outside_static_website_inputs(self):
        relative = REGISTRY.relative_to(ROOT)
        self.assertEqual(relative.parent, Path("docs/localization"))
        self.assertFalse(REGISTRY.is_symlink())
        self.assertFalse(REGISTRY.parent.is_symlink())
        for site_input in (ROOT / "site", ROOT / "docs" / "website"):
            self.assertFalse(any(site_input.rglob(REGISTRY.name)))
            for tag in PLANNED:
                self.assertFalse((site_input / tag).exists())


if __name__ == "__main__":
    unittest.main()
