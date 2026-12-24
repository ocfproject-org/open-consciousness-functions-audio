import tempfile
import unittest
from pathlib import Path

import rehearse_historical_preparation as review
from rehearse_pt_br_official_rollout import inventory, fingerprint


class HistoricalPreparationJoin(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.base, self.history, self.prep, self.out = (
            self.root / name for name in ("base", "history", "prep", "out"))
        self.shared = {
            "index.html", "catalog.json", "documentation-index.json", "source.json",
            "assets/data/smart-play/registry.json", "native-apps/index.html",
            "es/native-apps/index.html", "pt-br/native-apps/index.html",
            "es/transcriptions/preparation-learning-es.txt",
            "pt-br/transcriptions/preparation-learning-pt-br.txt",
            "staging-language.js",
        }
        paths = self.shared | review.HISTORY_PATHS | set(review.preparation.ROUTES)
        for name in paths:
            for location, contents in (
                    (self.base, b"baseline"),
                    (self.history, b"historical" if name in review.HISTORY_PATHS else b"baseline"),
                    (self.prep, b"preparation" if name in review.PREPARATION_PATHS else b"baseline")):
                self.write(location, name, contents)
        self.write(self.prep, review.preparation.ADDED, b"scoped preparation runtime")

    def write(self, root, name, data):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_combines_only_disjoint_paths_and_replays_exact_pin(self):
        base, history, prep = (inventory(p) for p in (self.base, self.history, self.prep))
        expected = review.combined_inventory(base, history, prep)
        result = review.join_outputs(self.base, self.history, self.prep, self.out,
                                     fingerprint(expected))
        self.assertEqual(set(result["changed_paths"]), review.HISTORY_PATHS | review.PREPARATION_PATHS)
        self.assertEqual(inventory(self.out), expected)
        for name in self.shared:
            self.assertEqual((self.out / name).read_bytes(), (self.base / name).read_bytes())
        self.write(self.out, "catalog.json", b"local disposable change")
        self.assertEqual(inventory(self.base), base)
        self.assertEqual(inventory(self.history), history)
        self.assertEqual(inventory(self.prep), prep)

    def test_rejects_unrelated_english_contract_audio_or_installer_change(self):
        for name in ("index.html", "catalog.json", "assets/data/smart-play/registry.json",
                     "native-apps/index.html", "es/transcriptions/preparation-learning-es.txt"):
            with self.subTest(path=name):
                self.write(self.prep, name, b"unapproved")
                with self.assertRaisesRegex(ValueError, "Unexpected post-installer Preparation delta"):
                    review.join_outputs(self.base, self.history, self.prep, self.out)
                self.assertFalse(self.out.exists())
                self.write(self.prep, name, b"baseline")

    def test_rejects_historical_overlapping_preparation_and_new_path(self):
        for name in (next(iter(review.preparation.ROUTES)), "extra.html"):
            with self.subTest(path=name):
                self.write(self.history, name, b"unapproved")
                with self.assertRaisesRegex(ValueError, "Unexpected historical overlay delta"):
                    review.join_outputs(self.base, self.history, self.prep, self.out)
                self.assertFalse(self.out.exists())
                if name in review.preparation.ROUTES:
                    self.write(self.history, name, b"baseline")
                else:
                    (self.history / name).unlink()

    def test_missing_route_or_scoped_runtime_fails_closed(self):
        for location, paths, diagnostic in (
                (self.history, review.HISTORY_PATHS, "Missing historical overlay path: "),
                (self.prep, review.PREPARATION_PATHS, "Missing Preparation overlay path: ")):
            for name in sorted(paths):
                with self.subTest(overlay=location.name, path=name):
                    path = location / name
                    contents = path.read_bytes()
                    path.unlink()
                    inputs = tuple(inventory(p) for p in (self.base, self.history, self.prep))
                    with self.assertRaises(ValueError) as error:
                        review.join_outputs(self.base, self.history, self.prep, self.out)
                    self.assertEqual(str(error.exception), diagnostic + name)
                    self.assertFalse(self.out.exists())
                    self.assertEqual(tuple(inventory(p) for p in (self.base, self.history, self.prep)), inputs)
                    path.write_bytes(contents)

    def test_missing_baseline_route_or_removed_unrelated_path_is_rejected(self):
        for root, name, diagnostic in (
                (self.base, sorted(review.HISTORY_PATHS)[0], "Missing admitted historical or Preparation route"),
                (self.base, sorted(review.preparation.ROUTES)[0], "Missing admitted historical or Preparation route"),
                (self.history, "catalog.json", "Unexpected historical overlay delta"),
                (self.prep, "catalog.json", "Unexpected post-installer Preparation delta")):
            with self.subTest(overlay=root.name, path=name):
                path = root / name
                contents = path.read_bytes()
                path.unlink()
                with self.assertRaisesRegex(ValueError, diagnostic):
                    review.join_outputs(self.base, self.history, self.prep, self.out)
                self.assertFalse(self.out.exists())
                path.write_bytes(contents)

    def test_wrong_output_fingerprint_and_existing_output_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "independently measured receipt"):
            review.join_outputs(self.base, self.history, self.prep, self.out, "0" * 64)
        self.assertFalse(self.out.exists())
        self.out.mkdir()
        self.write(self.out, "sentinel", b"keep")
        with self.assertRaisesRegex(ValueError, "new output"):
            review.join_outputs(self.base, self.history, self.prep, self.out)
        self.assertEqual((self.out / "sentinel").read_bytes(), b"keep")
