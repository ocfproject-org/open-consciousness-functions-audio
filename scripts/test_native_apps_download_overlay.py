from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from native_apps_download_overlay import (
    ROUTES, compose, fingerprint, inventory, old_links, patch_page, read_plan, new_links, read_pins,
)


PLAN = Path(__file__).resolve().parents[1] / "docs/localization/native-apps-download-overlay.json"


def fixture():
    def paragraphs(section):
        return ("<p>" + " ".join(f'<a href="{href}">Old</a>' for href in old_links()[section])
                + "</p>\n")
    return (
        '<html lang="en-US"><head><title>Existing</title></head><body>unchanged'
        '<article class="docs-content"><h1 id="install-ocf-apps">Install</h1>\n'
        '<h2 id="android">Android</h2>\n'
        '<h3 id="download-directly-from-github">GitHub</h3>\n'
        + paragraphs("android")
        + '<h3 id="closed-alpha-on-google-play">Play</h3><p>Existing Play route</p>\n'
        '<h2 id="linux">Linux</h2>\n' + paragraphs("linux")
        + '<h2 id="windows">Windows</h2>\n' + paragraphs("windows")
        + '<h2 id="macos">macOS</h2><p>No public installer</p>\n'
        '<h2 id="iphone-and-ipad">iPhone</h2>\n' + paragraphs("iphone")
        + '<h2 id="keep-your-data-when-updating">Data</h2><p>Keep data</p>'
        '</article><footer>Existing</footer></body></html>'
    ).encode()


class NativeAppsDownloadOverlayTests(unittest.TestCase):
    def test_only_three_routes_and_exact_shell_are_changed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline = root / "baseline"
            for route in ROUTES.values():
                path = baseline / route
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(fixture())
            runtime = baseline / "catalog.json"
            runtime.write_bytes(b'{"unchanged":true}')
            before = inventory(baseline)
            plan = read_plan(PLAN)
            plan["baseline_tree_sha256"] = fingerprint(before)
            result = compose(plan, baseline, root / "out")
            self.assertEqual(inventory(baseline), before)
            self.assertEqual(set(result["changed_routes"]), set(ROUTES.values()))
            self.assertEqual(result["unchanged_files"], 1)
            self.assertEqual((root / "out/catalog.json").read_bytes(), runtime.read_bytes())
            for locale, route in ROUTES.items():
                updated = (root / "out" / route).read_bytes()
                for unchanged in (b'<title>Existing</title>', b'<footer>Existing</footer>',
                                  b'Existing Play route', b'No public installer', b'Keep data'):
                    self.assertIn(unchanged, updated)
                for section, urls in new_links().items():
                    for url in urls:
                        self.assertIn(url.encode(), updated, section)
                linux = read_pins()["linux-deb"]
                self.assertIn(f"sudo apt install ./ocf-preview_0.1.0-alpha.{linux}_linux_amd64.deb".encode(), updated)
                self.assertNotIn(b"alpha.247", updated)
                self.assertNotIn(b"alpha.248", updated)
                self.assertNotIn(b"alpha.238", updated)
                self.assertIn(b"https://github.com/ocfproject-org/ocf-app-labs/releases", updated)
                self.assertIn(b"Stillwater 3D", updated)
                visualizer = {"en-US": "Visualizer", "es": "Visualizador",
                              "pt-BR": "Visualizador"}[locale]
                optional = {"en-US": "optional visuals to audio in OCF",
                            "es": "efectos visuales opcionales al audio de OCF",
                            "pt-BR": "efeitos visuais opcionais ao áudio do OCF"}[locale]
                windows = {"en-US": "The Windows download does not include the Visualizer.",
                           "es": "La descarga para Windows no incluye el visualizador.",
                           "pt-BR": "O download para Windows não inclui o visualizador."}[locale]
                self.assertNotIn(b"Eyes Open", updated)
                self.assertEqual(updated.count(f"<strong>{visualizer}</strong>".encode()), 2)
                self.assertEqual(updated.count(optional.encode()), 2)
                self.assertIn(windows.encode(), updated)
                self.assertEqual(updated.count(b"Original MilkDrop"), 2)
                self.assertIn(b"TestFlight", updated)
                self.assertEqual(updated, patch_page(fixture(), plan["sections"][locale]))

    def test_wrong_baseline_or_old_link_fails_without_output(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline = root / "baseline"
            baseline.mkdir()
            plan = read_plan(PLAN)
            with self.assertRaisesRegex(ValueError, "freshly admitted"):
                compose(plan, baseline, root / "out")
            self.assertFalse((root / "out").exists())
        plan = read_plan(PLAN)
        with self.assertRaisesRegex(ValueError, "Installer links changed"):
            patch_page(fixture().replace(b"SHA256SUMS-android.txt", b"SHA256SUMS-ios.txt"),
                       plan["sections"]["en-US"])

    def test_swapped_new_checksum_and_ambiguous_heading_fail(self):
        plan = read_plan(PLAN)
        changed = deepcopy(plan["sections"]["es"])
        changed["android"] = changed["android"].replace(
            "_android_arm64.apk.sha256", "_android_x64.apk.sha256")
        with self.assertRaisesRegex(ValueError, "Installer links changed"):
            patch_page(fixture(), changed)
        ambiguous = fixture().replace(b'<h2 id="linux">Linux</h2>',
                                      b'<h2 id="linux">Linux</h2><h2 id="linux">Linux</h2>')
        with self.assertRaisesRegex(ValueError, "Expected one installer heading linux"):
            patch_page(ambiguous, plan["sections"]["es"])


if __name__ == "__main__":
    unittest.main()
