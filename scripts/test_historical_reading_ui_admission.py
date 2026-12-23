import tempfile
import unittest
from pathlib import Path

from historical_reading_ui_admission import PATHS, admitted_updates, file_set, patch_page


def page(locale, version="locale-routine-1", body="Approved body"):
    return (
        f'<html><body>{body}<script src="../practice-assets/js/morning-{locale}.js'
        f'?v={version}"></script></body></html>'
    ).encode()


class HistoricalReadingUiAdmission(unittest.TestCase):
    def test_only_exact_script_version_is_applied_to_admitted_html(self):
        root = page("es", body="Different admitted localized title and body")
        result = patch_page(root, page("es"), page("es", "historical-reading-1"), "es")
        self.assertEqual(result, root.replace(b"locale-routine-1", b"historical-reading-1"))

    def test_wrong_old_asset_slot_and_html_content_edit_fail(self):
        with self.assertRaisesRegex(ValueError, "reviewed script version"):
            patch_page(page("es", "older"), page("es"), page("es", "historical-reading-1"), "es")
        with self.assertRaisesRegex(ValueError, "reviewed script version"):
            patch_page(page("es"), page("es"), page("es", "historical-reading-1", "Unknown"), "es")
        with self.assertRaisesRegex(ValueError, "exact localized"):
            patch_page(page("es"), page("es") + page("es"), page("es", "historical-reading-1"), "es")

    def test_requires_four_paths_and_exact_old_normalized_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, proposed = {}, {}
            for locale in ("es", "pt-br"):
                html, js = file_set(locale)
                source[html], source[js] = page(locale), b"const cue='preserved';\n"
                proposed[html], proposed[js] = page(locale, "historical-reading-1"), b"const cue='localized';\n"
                for name in (html, js):
                    current = root / name
                    current.parent.mkdir(parents=True, exist_ok=True)
                    current.write_bytes(source[name])
            self.assertEqual(set(admitted_updates(root, source, proposed)), PATHS)
            with self.assertRaisesRegex(ValueError, "Unexpected localized"):
                admitted_updates(root, source, proposed | {"my-morning/index.html": b"no"})
            (root / file_set("es")[1]).write_bytes(b"unexpected active runtime")
            with self.assertRaisesRegex(ValueError, "pinned practice UI"):
                admitted_updates(root, source, proposed)
