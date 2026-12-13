from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from es_theme_preview import compile_theme
from preview_es_learn import DRAFT, MARKER, PREVIEW_PATH, ROOT, render
from validate_site import validate_site


class ThemePreviewTests(unittest.TestCase):
    def test_preview_only_preferences_include_all_modes_and_no_audio_options(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            report = render(out, onboarding=True, stereo=True, theme=True)
            self.assertEqual(report["pages"], 14)
            self.assertTrue(report["theme_preferences"])
            for page in (out / PREVIEW_PATH).rglob("*.html"):
                html = page.read_text(encoding="utf-8")
                for marker in (MARKER, "Preferencias", "Cerrar las preferencias", "Tema: Del sistema"):
                    self.assertIn(marker, html)
                self.assertNotIn('id="edition-filter"', html)
                self.assertNotIn("preferences-backup.js", html)
            script = (out / PREVIEW_PATH / "assets/theme-preferences.js").read_text(encoding="utf-8")
            for mode in ("Del sistema", "Claro", "Oscuro", "Negro"):
                self.assertIn(mode, script)
            self.assertNotIn("fetch(", script)
            self.assertNotIn("XMLHttpRequest", script)
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)

    def test_exact_theme_and_modal_client_upstream_and_portable_line_endings(self):
        _, _, generated = compile_theme(ROOT, DRAFT)
        with TemporaryDirectory() as tmp:
            alternate = Path(tmp)
            for name in ("docs.js", "preferences.js"):
                target = alternate / "site/assets/js" / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((ROOT / "site/assets/js" / name).read_text(encoding="utf-8")
                                   .replace("\n", "\r\n").encode())
            self.assertEqual(compile_theme(alternate, DRAFT)[2], generated)
            target.write_text(target.read_text(encoding="utf-8").replace("dialog.showModal()", "dialog.show()"),
                              encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "English theme/modal source changed"):
                compile_theme(alternate, DRAFT)
