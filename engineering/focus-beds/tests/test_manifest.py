import json
from pathlib import Path
import tempfile
import unittest

from build_focus_beds_manifest import collect, PRESET_HASHES
from render_focus_beds import FARFIELD_COMMIT, OVERLAP, PERIOD, RATE, SEED, SOURCES, digest


class ManifestTests(unittest.TestCase):
    def test_versioned_inventory_and_reject_missing_or_wrong_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for level, (preset, index) in SOURCES.items():
                audio = folder / f"ocf-focus-{level}-farfield.flac"
                audio.write_bytes(str(level).encode())
                audio.with_suffix(".json").write_text(json.dumps({
                    "focus": level, "file": audio.name, "seconds": PERIOD,
                    "sample_rate": RATE, "channels": 2, "frames": RATE * PERIOD,
                    "bytes": 2, "sha256": digest(audio), "engine_commit": FARFIELD_COMMIT,
                    "preset": f"{preset}.yaml", "preset_sha256": PRESET_HASHES[level],
                    "hold_segment_index": index, "seed": SEED, "overlap_seconds": OVERLAP,
                    "quality": {"peak": .5, "stereo_difference_rms": .1, "blend_rms_ratio_min": .8,
                                "blend_rms_ratio_max": 1.1, "seam_delta": [.001, .002],
                                "nearby_delta_p99": [.004, .004]},
                }))
            self.assertEqual([bed["focus"] for bed in collect(folder, "focus-beds-0.3.0")["beds"]],
                             [10, 11, 12, 15, 21])
            with self.assertRaises(ValueError):
                collect(folder, "audio-0.3.0")
            audio.write_bytes(b"XX")
            with self.assertRaisesRegex(ValueError, "Receipt"):
                collect(folder, "focus-beds-0.3.0")
            audio.unlink()
            with self.assertRaises(FileNotFoundError):
                collect(folder, "focus-beds-0.3.0")
