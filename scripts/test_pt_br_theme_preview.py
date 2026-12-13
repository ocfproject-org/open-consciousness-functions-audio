from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from preview_pt_br_install import ROUTE_PREFIX, render
from validate_site import validate_site


class PortugueseThemePreviewTests(unittest.TestCase):
    def test_all_local_pages_offer_actual_theme_and_no_unavailable_audio_setting(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "preview"
            report = render(output, listening=True, learn=True, contribution=True, theme=True)
            self.assertEqual(report["pages"], 15)
            self.assertTrue(report["theme_preferences"])
            pages = list((output / ROUTE_PREFIX).rglob("index.html"))
            self.assertEqual(len(pages), 15)
            for path in pages:
                html = path.read_text(encoding="utf-8")
                for label in ("Preferências", "Fechar preferências", "Tema: Sistema", "theme-preferences.js"):
                    self.assertIn(label, html)
                self.assertNotIn("edition-filter", html)
                self.assertNotIn("preferences-backup.js", html)
            js = (output / ROUTE_PREFIX / "assets/theme-preferences.js").read_text(encoding="utf-8")
            for mode in ("Sistema", "Claro", "Escuro", "Preto"):
                self.assertIn(mode, js)
            self.assertNotIn("fetch(", js)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(output)
