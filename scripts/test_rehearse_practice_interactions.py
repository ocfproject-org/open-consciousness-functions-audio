"""Exercise exact occurrence admission and normalized official slots."""
import unittest

from rehearse_practice_interactions import patch


class PracticeInteractions(unittest.TestCase):
    def test_reviewed_slot_preserves_all_unrelated_bytes(self):
        data = b'<head>unchanged</head><p>Old</p><a href="/kept/">Keep</a>'
        edits = [{"before": "Old", "after": "Nuevo", "count": 1}]
        self.assertEqual(patch(data, edits),
                         b'<head>unchanged</head><p>Nuevo</p><a href="/kept/">Keep</a>')

    def test_refuses_missing_duplicate_or_wrong_count(self):
        edits = [{"before": "Old", "after": "Novo", "count": 1}]
        for bad in (b"Different", b"Old Old"):
            with self.assertRaisesRegex(ValueError, "does not match"):
                patch(bad, edits)

    def test_official_normalization_and_unicode(self):
        edits = [{"before": "/ocf-website-staging/pt-br/Old",
                  "after": "/ocf-website-staging/pt-br/Novo coração", "count": 1}]
        self.assertEqual(patch(b"/pt-br/Old", edits, official=True),
                         "/pt-br/Novo coração".encode())
