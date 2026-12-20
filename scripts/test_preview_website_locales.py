import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import preview_website_locales as preview


class PairedLocalePreviewTest(unittest.TestCase):
    def test_refuses_wrong_core_revision(self):
        with patch.object(preview, "git", return_value=b"unexpected\n"):
            with self.assertRaisesRegex(ValueError, "Unexpected Core commit"):
                preview.verify_head(Path("from-tests"), preview.CORE)

    def test_refuses_output_inside_english(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "outside all sources"):
                preview.build(root / "audio", root / "core", root / "english", root / "english" / "_preview")

    def test_guide_uses_escaped_visible_text_and_stable_ids(self):
        fid = "OCF-FND-001"
        command = "OCF-CMD-FND-001-PRIMARY"
        historical = "OCF-CMD-FND-001-LEGACY-01"
        item = {
            "title": {"text": "Función <escapada>"},
            "description": {"text": 'Descripción'},
            "activation": {"command_id": command, "display_cue": {"text": "ACTIVA"},
                           "spoken_cue": {"text": "Activa"}, "procedure_steps": [{"instruction": {"text": "Paso"}}]},
            "secondary_commands": [{"command_id": historical,
                                    "control": {"phrase_ref": {"source": "legacy-command"}}}],
        }
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            rows = {fid: (item, "unused digest")}
            preview.render_guides(root, "es", rows, rows)
            index = (root / "functions/index.html").read_text()
            page = (root / "functions" / fid / "index.html").read_text()
            self.assertIn('lang="es"', page)
            self.assertIn('name="robots" content="noindex,nofollow,noarchive"', page)
            self.assertIn(f'href="{fid}/"', index)
            self.assertIn("&lt;escapada&gt;", page)
            self.assertIn(f'id="{command}"', page)
            self.assertIn("<ol><li>Paso</li></ol>", page)
            self.assertNotIn(historical, page)
            broken = {fid: ({**item, "secondary_commands": []}, "unused digest")}
            with self.assertRaisesRegex(ValueError, "command identities diverge"):
                preview.render_guides(root, "es", broken, rows)


if __name__ == "__main__":
    unittest.main()
