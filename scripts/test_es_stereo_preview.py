from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from es_stereo_preview import compile_stereo, ROUTE
from preview_es_learn import DRAFT, MARKER, PREVIEW_PATH, ROOT, render
from validate_site import validate_site


class StereoPreviewTests(unittest.TestCase):
    def test_route_has_entire_visible_component_and_both_way_device_links(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            report = render(out, onboarding=True, stereo=True)
            self.assertEqual(report["pages"], 14)
            self.assertFalse(report["published"])
            base = out / PREVIEW_PATH
            html = (base / ROUTE / "index.html").read_text(encoding="utf-8")
            for token in (MARKER, "Comprueba el canal", "Reproducir izquierdo",
                          "Reproducir derecho", "Detener prueba", "Todo listo", "requiere JavaScript"):
                self.assertIn(token, html)
            for guide in ("android", "ios", "linux", "macos", "windows"):
                self.assertIn(f'href="../{guide}/"', html)
                self.assertIn('href="../stereo-check/#stereo-test"',
                              (base / f"listening/{guide}/index.html").read_text(encoding="utf-8"))
            self.assertIn("../listening/stereo-check/#stereo-test",
                          (base / "start/index.html").read_text(encoding="utf-8"))
            with self.assertRaisesRegex(ValueError, "not a Pages input"):
                validate_site(out)

    def test_compiled_audio_is_original_component_only_and_fails_on_drift(self):
        _, _, script = compile_stereo(ROOT, DRAFT)
        self.assertIn("Math.floor(context.sampleRate * 0.8)", script)
        self.assertIn("samples[i] = 0.04 * envelope", script)
        self.assertIn("Se reproduce solo el canal derecho.", script)
        self.assertIn("Se reproduce solo el canal izquierdo.", script)
        self.assertNotIn("fetch(", script)
        self.assertNotIn("XMLHttpRequest", script)
        self.assertNotIn("const legacyParams", script)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "site/assets/js/docs.js"
            target.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "site/assets/js/docs.js", target)
            upstream = target.read_text(encoding="utf-8")
            target.write_bytes(upstream.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(compile_stereo(root, DRAFT)[2], script)
            target.write_text(upstream.replace("0.04 * envelope", "0.05 * envelope"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "English stereo client behavior changed"):
                compile_stereo(root, DRAFT)
