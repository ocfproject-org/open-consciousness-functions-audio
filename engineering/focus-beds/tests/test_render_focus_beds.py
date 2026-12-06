from pathlib import Path
import tempfile
import unittest

import numpy as np
import soundfile as sf

from render_focus_beds import RATE, hold, ring_edges, stats


class FocusBedTests(unittest.TestCase):
    def test_hold_removes_entrance_exit_and_edge_fade(self):
        source = {"sample_rate": RATE, "segments": [
            {"groups": [{"name": "intro"}]},
            {"groups": [{"name": "body"}], "overlap": 2},
        ], "emerge": True}
        actual = hold(source, 10, 1, 1212)
        self.assertEqual(actual["segments"], [{"groups": [{"name": "body"}], "duration": 1212}])
        self.assertFalse(actual["emerge"])
        self.assertEqual(actual["output"]["edge_fade_s"], 0)
        self.assertEqual(source["segments"][1]["overlap"], 2)

    def test_ring_starts_at_natural_continuation(self):
        source = np.arange(30, dtype=float).reshape((15, 2))
        result = ring_edges(source, 11, 4)
        np.testing.assert_allclose(result[0], source[11])
        np.testing.assert_allclose(result[-1], source[3], atol=1e-12)
        with self.assertRaises(ValueError):
            ring_edges(source, 9, 6)

    def test_stereo_fixture_and_click_rejection(self):
        t = np.arange(4 * RATE) / RATE
        stereo = .18 * np.stack((np.sin(2*np.pi*220*t), np.sin(2*np.pi*224*t)), axis=1)
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "bed.flac"
            sf.write(file, stereo, RATE, subtype="PCM_24")
            self.assertGreater(stats(file, len(t), RATE)["stereo_difference_rms"], .1)
            with self.assertRaises(ValueError):
                stats(file, len(t) - 1, RATE)
            stereo[0] = [.65, -.65]
            sf.write(file, stereo, RATE, subtype="PCM_24")
            with self.assertRaisesRegex(ValueError, "join"):
                stats(file, len(t), RATE)
