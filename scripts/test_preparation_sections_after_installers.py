import unittest
from unittest.mock import patch

import preparation_sections_after_installers as review


class PreparationAfterInstallers(unittest.TestCase):
    def test_installer_delta_and_unknown_fingerprint_fail_closed(self):
        practice = {path: "old" for path in review.INSTALLER_PATHS} | {"catalog.json": "unchanged"}
        installer_tree = practice | {path: "new" for path in review.INSTALLER_PATHS}
        label = "alpha.248-mixed"
        with patch.object(review, "fingerprint", side_effect=[review.PRACTICE, review.INSTALLERS[label]]):
            review.verify_installer_pair(practice, installer_tree, label)
        with patch.object(review, "fingerprint", side_effect=[review.PRACTICE, "unknown"]):
            with self.assertRaisesRegex(ValueError, "artifact fingerprint"):
                review.verify_installer_pair(practice, installer_tree, label)
        with patch.object(review, "fingerprint", side_effect=[review.PRACTICE, review.INSTALLERS[label]]):
            with self.assertRaisesRegex(ValueError, "outside exactly"):
                review.verify_installer_pair(practice, installer_tree | {"catalog.json": "new"}, label)

    def test_four_preparation_paths_with_installer_links_unchanged(self):
        before = {path: "old" for path in review.ROUTES} | {"native-apps/index.html": "installer"}
        after = before | {path: "new" for path in review.PREPARATION_PATHS}
        review.verify_preparation_delta(before, after)
        with self.assertRaisesRegex(ValueError, "Unexpected post-installer"):
            review.verify_preparation_delta(before, after | {"native-apps/index.html": "wrong"})
        lost = after.copy()
        del lost[next(iter(review.ROUTES))]
        with self.assertRaises(ValueError):
            review.verify_preparation_delta(before, lost)
