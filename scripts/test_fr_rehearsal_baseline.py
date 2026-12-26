"""The prior deployment and new installer candidate must be compared independently."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from native_apps_download_overlay import ROUTES, compose, fingerprint, inventory, read_plan
from rehearse_fr_baseline import rehearse
from test_native_apps_download_overlay import fixture

ROOT = Path(__file__).resolve().parents[1]


class FrenchRehearsalBaselineTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.practice = self.root / "practice"
        for route in ROUTES.values():
            target = self.practice / route
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(fixture())
        (self.practice / "catalog.json").write_bytes(b'{"unchanged":true}')
        self.before = inventory(self.practice)
        self.installer = read_plan(ROOT / "docs/localization/native-apps-download-overlay.json")
        self.installer["baseline_tree_sha256"] = fingerprint(self.before)
        self.expected = compose(self.installer, self.practice, self.root / "independent")
        self.plan = json.loads((ROOT / "docs/localization/fr-pages-rehearsal.json").read_bytes())
        self.plan["baseline"].update(practice_tree_sha256=fingerprint(self.before),
                                     rollback_native_tree_sha256="a" * 64,
                                     tree_sha256=self.expected["output_tree_sha256"],
                                     files=len(self.before))
        self.practice_proof = {"output_tree_sha256": fingerprint(self.before),
                               "english_and_app_contracts_unchanged": True,
                               "original_affirmation_data_unchanged": True}
        self.rollback_proof = self.expected | {"output_tree_sha256": "a" * 64}

    def test_verified_new_installer_baseline_preserves_practice_tree(self):
        result = rehearse(self.plan, self.practice_proof, self.rollback_proof,
                          self.installer, self.practice, self.root / "out")
        self.assertEqual(result, self.expected)
        self.assertEqual(inventory(self.practice), self.before)
        self.assertEqual(inventory(self.root / "out"), inventory(self.root / "independent"))

    def test_prior_proof_or_candidate_drift_fails_without_output(self):
        for key in ("practice", "rollback", "candidate", "disabled-installer"):
            with self.subTest(key=key):
                plan, practice, rollback, installer = map(
                    deepcopy, (self.plan, self.practice_proof, self.rollback_proof, self.installer))
                if key == "practice":
                    practice["output_tree_sha256"] = "0" * 64
                elif key == "rollback":
                    rollback["output_tree_sha256"] = "0" * 64
                elif key == "candidate":
                    plan["baseline"]["tree_sha256"] = "0" * 64
                else:
                    installer["enabled"] = False
                with self.assertRaises(ValueError):
                    rehearse(plan, practice, rollback, installer, self.practice, self.root / "out")
                self.assertFalse((self.root / "out").exists())
