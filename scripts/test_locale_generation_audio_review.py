"""Exercise the independent text-only Audio receipt entry point against real source."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import locale_generation_audio_review as producer

ROOT = Path(__file__).resolve().parents[1]
KNOWN_BLOBS = (
    "f2cce6201c435c4e5e827c5d6e0a6498b54bdb64",
    "950351bcfcf01cdc80a5d701f2b180f718606b01",
    "a1f024312fcdc583c5185d69da89cf1173d2dee0",
    "fe0d99859c3e6a43e4fee85a28d7ef2e4ad2eac5",
    "27f81235a73649e7430287ab0e4054d4399922f6",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reference_bytes(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


class AudioReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="ocf-audio-source-fixture-")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name) / "repo"
        subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", str(ROOT), str(cls.root)], check=True)
        cls.rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        subprocess.run(["git", "checkout", "--quiet", "--detach", cls.rev], cwd=cls.root, check=True)
        cls.raw = {p: subprocess.check_output(["git", "cat-file", "blob", b], cwd=cls.root)
                   for p, b in zip(producer.PATHS, KNOWN_BLOBS)}
        # Independent review pins come from previously audited Git objects, never
        # from candidate-generated receipts or bytes. Require the actual checkout
        # to match that original content through the production entry point.
        cls.english = json.loads(subprocess.check_output(
            ["node", "-e", "process.stdout.write(JSON.stringify(require(process.argv[1])))",
             str(cls.root / producer.PATHS[0])]))
        originals = json.loads(cls.raw[producer.PATHS[3]])
        english_aff = {"schema": 1, "locale": "en-US", "status": "canonical",
                       "categoryIds": list(cls.english["categories"]), "lines": cls.english["lines"]}
        english_hist = {
            "schema": 1, "locale": "en-US", "status": "canonical-original",
            "originalSourceCommit": originals["source_commit"], "sources": originals["sources"],
            "convention": None,
            "rows": [{"id": row["id"], "original": row, "display": {"title": row["title"], "cue": row["text"]}}
                     for row in originals["rows"]],
        }
        cls.pins = {
            "schema": 1, "audioRevision": cls.rev,
            "sourceSha256": {p: digest(raw) for p, raw in cls.raw.items()},
            "sourceGitBlobs": dict(zip(producer.PATHS, KNOWN_BLOBS)),
            "englishSha256": {"affirmations": digest(reference_bytes(english_aff)),
                              "historical": digest(reference_bytes(english_hist))},
        }

    def call(self, pins=None, revision=None):
        return producer.review(self.root, "a" * 40, revision or self.rev, 2, pins or self.pins)

    def test_actual_source_receipts_and_projection(self):
        result = self.call()
        self.assertEqual(set(result["audioReceipts"]), set(producer.LOCALES))
        self.assertFalse(any(result[k] for k in ("productionAuthorized", "recordingReceiptVerified",
                                                "publicationDescriptorAdmitted", "authoredTimingVerified")))
        for locale in producer.LOCALES:
            for kind, key, count in (("affirmations", "affirmation", 783), ("historical", "historical", 65)):
                receipt = result["audioReceipts"][locale][kind]
                raw = base64.b64decode(result["audioBytesBase64"][locale][kind], validate=True)
                self.assertEqual((receipt["kind"], receipt["locale"], receipt["sequence"],
                                  receipt["coreRevision"], receipt["audioRevision"]),
                                 (kind, locale, 2, "a" * 40, self.rev))
                self.assertEqual((receipt["bytes"], receipt["sha256"]), (len(raw), digest(raw)))
                self.assertEqual(len(receipt["identities"][key]), count)
                self.assertEqual(receipt["identities"], result["audioReceipts"]["en-US"][kind]["identities"])
                document = json.loads(raw)
                if kind == "affirmations":
                    self.assertEqual([r["id"] for r in document["lines"]], [r["id"] for r in self.english["lines"]])
                    self.assertEqual([r["category"] for r in document["lines"]], [r["category"] for r in self.english["lines"]])
                    self.assertEqual(sum(r.get("archived", False) for r in document["lines"]), 36)
                    if locale != "en-US":
                        draft = json.loads(self.raw[producer.PATHS[1 if locale == "es" else 2]])
                        self.assertEqual({r["id"]: r["text"] for r in document["lines"]}, draft["entries"])
                    else:
                        self.assertEqual(document["lines"], self.english["lines"])
                elif locale != "en-US":
                    self.assertEqual(document["status"], "provisional-reading-translation")
                    self.assertEqual([r["original"] for r in document["rows"]],
                                     json.loads(self.raw[producer.PATHS[3]])["rows"])
                    self.assertTrue(all(r["display"]["cue"].startswith(("Activa" if locale == "es" else "Ative") + ": ")
                                        for r in document["rows"]))

    def test_wrong_pins_or_revision(self):
        for field, key in (("sourceSha256", producer.PATHS[0]),
                           ("sourceGitBlobs", producer.PATHS[1]), ("englishSha256", "historical")):
            with self.subTest(field=field):
                pins = copy.deepcopy(self.pins)
                pins[field][key] = "0" * len(pins[field][key])
                with self.assertRaisesRegex(ValueError, "pin"):
                    self.call(pins)
        changed = copy.deepcopy(self.pins)
        changed["audioRevision"] = "b" * 40
        with self.assertRaisesRegex(ValueError, "clean"):
            self.call(changed, "b" * 40)

    def test_dirty_and_invalid_generation_rejected(self):
        marker = self.root / "untracked-review-fixture"
        marker.write_text("dirty", encoding="utf-8")
        try:
            with self.assertRaisesRegex(ValueError, "clean"):
                self.call()
        finally:
            marker.unlink()
        with self.assertRaisesRegex(ValueError, "sequence"):
            producer.review(self.root, "a" * 40, self.rev, True, self.pins)

    def test_projection_rejects_missing_duplicate_or_mixed_content(self):
        draft = json.loads(self.raw[producer.PATHS[1]])
        wrong = copy.deepcopy(draft)
        wrong["entries"].pop(next(iter(wrong["entries"])))
        for item in (wrong, {**draft, "locale": "pt-BR"},
                     {**draft, "sourceGitBlob": "0" * 40}):
            with self.assertRaises(ValueError):
                producer.project_affirmations(self.english, item, "es", KNOWN_BLOBS[0])
        dup = copy.deepcopy(self.english)
        dup["lines"].append(dup["lines"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            producer.project_affirmations(dup, None, "en-US", KNOWN_BLOBS[0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            producer.strict_json(b'{"same":1,"same":2}')
        historical = json.loads(self.raw[producer.PATHS[4]])
        historical["rows"].pop(next(iter(historical["rows"])))
        with self.assertRaises(ValueError):
            producer.project_historical(self.raw[producer.PATHS[3]], reference_bytes(historical), "es")

    def test_cli_does_not_overwrite_or_publish_failed_output(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            pins = parent / "pins.json"
            output = parent / "result.json"
            def cmd():
                return [sys.executable, str(ROOT / "scripts/locale_generation_audio_review.py"),
                        "--root", str(self.root), "--core-revision", "a" * 40,
                        "--audio-revision", self.rev, "--sequence", "2",
                        "--pins", str(pins), "--output", str(output)]
            bad = copy.deepcopy(self.pins)
            bad["englishSha256"]["affirmations"] = "0" * 64
            pins.write_bytes(reference_bytes(bad))
            self.assertNotEqual(subprocess.run(cmd(), capture_output=True).returncode, 0)
            self.assertFalse(output.exists())
            pins.write_bytes(reference_bytes(self.pins))
            subprocess.run(cmd(), check=True, capture_output=True)
            before = output.read_bytes()
            self.assertEqual(json.loads(before)["audioReceipts"], self.call()["audioReceipts"])
            self.assertNotEqual(subprocess.run(cmd(), capture_output=True).returncode, 0)
            self.assertEqual(output.read_bytes(), before)
            self.assertEqual(sorted(p.name for p in parent.iterdir()), ["pins.json", "result.json"])


if __name__ == "__main__":
    unittest.main()
