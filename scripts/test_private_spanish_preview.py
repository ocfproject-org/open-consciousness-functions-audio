"""Validate the private reader and ensure it cannot enter the Pages build."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from render_private_spanish_preview import ROUTE, render
from validate_website_locale_publication import validate_website_locale_publication


def fixture():
    return {
        "schema": "ocf-complete-session-text-preview/v1",
        "status": "provisional",
        "locale": "es",
        "function_id": "OCF-BOD-010",
        "scope": "default-narration-text-only",
        "official_audio_available": False,
        "production_authorized": False,
        "template": {
            "id": "OCF-TPL-SESSION-HPLUS-LOCKED-008",
            "revision": "OCF-SHARED-SESSION-003",
            "version": "8.0.0",
        },
        "events": [
            {
                "id": "function-opener.block" if i == 0 else
                "function-closer.block" if i == 42 else f"part-{i}",
                "section": "example",
                "key": f"test-{i}",
                "text": "Una línea de prueba. <script>\n\nOtra línea.",
            }
            for i in range(43)
        ],
    }


def render_fixture(data):
    blob = json.dumps(data, ensure_ascii=False).encode()
    return render(blob, expected_digest=hashlib.sha256(blob).hexdigest())


class PrivateSpanishPreviewTest(unittest.TestCase):
    def test_escapes_words_and_exposes_no_audio_or_alternates(self):
        html = render_fixture(fixture())
        self.assertIn('<html lang="es">', html)
        self.assertIn('content="noindex, nofollow"', html)
        self.assertIn('&lt;script&gt;</p><p>Otra línea.', html)
        self.assertEqual(html.count('class="event"'), 43)
        self.assertNotIn("<audio", html)
        self.assertNotIn('rel="alternate"', html)

    def test_rejects_bad_digest_and_wrong_scope(self):
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            render(json.dumps(fixture()).encode())
        for field, value in [
            ("locale", "en"), ("official_audio_available", True),
            ("production_authorized", True), ("events", []), ("template", {}),
        ]:
            data = fixture()
            data[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                render_fixture(data)

    def test_rejects_conflict_in_repeated_prompt_words(self):
        data = fixture()
        data["events"][1]["key"] = data["events"][0]["key"]
        data["events"][1]["text"] = "Texto distinto."
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            render_fixture(data)

    def test_public_guard_rejects_route_and_relocated_marker(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            route = root / ROUTE
            route.mkdir()
            with self.assertRaisesRegex(ValueError, "Draft locale appears"):
                validate_website_locale_publication(root)
            route.rmdir()
            (root / "index.html").write_text(render_fixture(fixture()), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Private locale preview"):
                validate_website_locale_publication(root)
