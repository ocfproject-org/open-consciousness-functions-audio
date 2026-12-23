"""Check that routine English releases cannot invalidate the locale overlay silently."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_website_locale_input_parity import RELEASE_INPUTS, verify_shared_inputs


class WebsiteLocaleInputParityTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.live = Path(temp.name) / "live"
        self.stage = Path(temp.name) / "stage"
        for relative in RELEASE_INPUTS:
            for root in (self.live, self.stage):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f"original {relative}", encoding="utf-8")

    def test_exact_snapshots_pass(self):
        self.assertEqual(tuple(verify_shared_inputs(self.live, self.stage)), RELEASE_INPUTS)

    def test_changed_source_or_catalog_requires_paired_refresh(self):
        for relative in RELEASE_INPUTS:
            with self.subTest(path=relative):
                (self.live / relative).write_bytes(b"updated")
                with self.assertRaisesRegex(ValueError, "App input differs at " + relative):
                    verify_shared_inputs(self.live, self.stage)
                (self.stage / relative).write_bytes(b"updated")
                self.assertIn(relative, verify_shared_inputs(self.live, self.stage))

    def test_no_success_if_a_staged_input_was_not_generated(self):
        relative = "assets/data/smart-play/registry.json"
        (self.stage / relative).unlink()
        with self.assertRaisesRegex(ValueError, "Missing app input " + relative):
            verify_shared_inputs(self.live, self.stage)
