"""Fail-closed admission tests for the opt-in Pages gate."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pt_br_pages_admission import load_plan


PLAN = Path(__file__).resolve().parents[1] / "docs/localization/pt-br-pages-rollout.json"


class Admission(unittest.TestCase):
    def change(self, mutate):
        original = json.loads(PLAN.read_text(encoding="utf-8"))
        mutate(original)
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "plan.json"
            file.write_text(json.dumps(original), encoding="utf-8")
            return load_plan(file)

    def test_exact_receipt(self):
        result = load_plan(PLAN)
        self.assertIn(result["enabled"], {"false", "true"})
        self.assertEqual(64, len(result["stage_sha256"]))
        self.assertEqual(64, len(result["baseline_sha256"]))
        self.assertEqual(64, len(result["output_sha256"]))
        self.assertEqual("github-pages-with-locales", result["baseline_artifact"])

    def test_only_explicit_provisional_noindex(self):
        for key, value in (("enabled", "true"), ("fallback", "pt-BR"),
                           ("indexable", True), ("status", "stable")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.change(lambda d: d.update({key: value}))

    def test_no_unpinned_source_or_artifact(self):
        with self.assertRaises(ValueError):
            self.change(lambda d: d.update(staging_commit="main"))
        with self.assertRaises(ValueError):
            self.change(lambda d: d["compact_baseline"].update(artifact="github-pages"))
        with self.assertRaises(ValueError):
            self.change(lambda d: d.update(output_tree_sha256="candidate"))


if __name__ == "__main__":
    unittest.main()
