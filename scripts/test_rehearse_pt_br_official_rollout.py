"""Regression tests for official PT-BR artifact composition; no network."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import rehearse_pt_br_official_rollout as rollout


def sample(relative, locale, staged=False, noindex=True):
    prefix = "/ocf-website-staging" if staged else ""
    targets = {key: prefix + route for key, route in rollout.targets(relative).items()
               if staged or key != rollout.PT}
    locales = {key: {"browserBases": [prefix] if key == "es" else [],
                     "home": prefix + {"en-US": "/", "es": "/es/", "pt-BR": "/pt-br/"}[key]}
               for key in targets}
    cfg = json.dumps({"current": locale, "fallback": "en-US", "targets": targets,
                      "locales": locales})
    marker = ' data-ocf-private-preview="preview"' if staged else ""
    meta = '<meta content="noindex,nofollow" name="robots">' if noindex else ""
    options = "".join(f'<option value="{key}">{key}</option>' for key in targets)
    links = "".join(f'<a href="{route}" lang="{key}">{key}</a>' for key, route in targets.items())
    nav = ('<nav id="ocf-staging-language"><details><summary aria-label="Idioma">X</summary>'
           '<form data-ocf-language-picker><label><select><option value="auto">Auto</option>'
           + options + '</select></label><button type="submit">Apply</button></form><noscript>'
           + links + '</noscript></details></nav>')
    script = f'<script src="{prefix}/{rollout.RUNTIME}?v=1" data-locale-config=\'{cfg}\'></script>'
    if relative == rollout.EXPERIMENT:
        nav = script = ""
    return (f'<html lang="{locale}"{marker}><head>{meta}{script}</head>'
            f'<body><header class="site-header docs-header">{nav}</header>'
            '<main>  Existing exact wording!<!-- preserve --> </main></body></html>')


class OfficialPreview(unittest.TestCase):
    def setup_tree(self, d):
        self.base, self.stage, self.output = (d / n for n in ("base", "stage", "output"))
        for root in (self.base, self.stage):
            root.mkdir()
            for p in (*rollout.RELEASE_INPUTS, rollout.RUNTIME, rollout.CSS):
                self.put(root, p, "byte-identical fixture")
        for n in range(89):
            relative = "index.html" if n == 0 else f"route-{n}/index.html"
            for locale, target in (("en-US", relative), ("es", "es/" + relative)):
                self.put(self.base, target, sample(relative, locale))
            self.put(self.stage, "pt-br/" + relative, sample(relative, rollout.PT, True))
        self.put(self.stage, "pt-br/" + rollout.EXPERIMENT, sample(rollout.EXPERIMENT, rollout.PT, True))
        self.put(self.base, rollout.STEREO, '<section id="stereo-test">Existing Spanish stereo</section>')
        self.put(self.stage, "pt-br/practice-assets/data/smart-play/registry.json", "byte-identical fixture")
        for root, file, stage_prefix, tag in (
            (self.base, "index.html", "", "live"),
            (self.stage, "pt-br/index.html", "/ocf-website-staging", "scope-1"),
        ):
            original = (root / file).read_text()
            worker = (f'<script src="{stage_prefix}/assets/js/smart-play/bootstrap.js?v={tag}" '
                      f'data-ocf-smart-play data-service-worker="{stage_prefix}/ocf-smart-worker.mjs?v={tag}" '
                      'data-session-key-edition="030"></script>')
            self.put(root, file, original.replace("</head>", worker + "</head>"))
        self.put(self.base, "robots.txt", "Original robots")
        self.put(self.stage, "robots.txt", "User-agent: *\nDisallow: /\n")
        self.put(self.stage, "es/index.html", "Staging English/Spanish must never be copied")
        self.put(self.stage, "pt-br/assets/local.js",
                 'const url="https://ocfproject-org.github.io/ocf-website-staging/start/";')

    @staticmethod
    def put(root, p, value):
        target = root / p
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(value, encoding="utf-8")

    def project(self, baseline_digest=None, stage_digest=None):
        with patch.object(rollout, "require_source"):
            return rollout.rehearse(self.base, self.stage, self.stage, self.output,
                                    stage_commit="1" * 40,
                                    baseline_sha256=baseline_digest or rollout.fingerprint(rollout.inventory(self.base)),
                                    stage_sha256=stage_digest or rollout.fingerprint(rollout.inventory(self.stage)))

    def test_complete_exact_injective_composition(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.setup_tree(Path(tmp))
            before = rollout.inventory(self.base)
            proof = self.project()
            self.assertEqual(90, proof["pt_noindex_pages"])
            self.assertEqual(178, proof["existing_nav_only_pages"])
            self.assertEqual(before, rollout.inventory(self.base))
            self.assertEqual(before[rollout.STEREO], rollout.digest(self.output / rollout.STEREO))
            self.assertEqual(before["robots.txt"], rollout.digest(self.output / "robots.txt"))
            self.assertIn("Existing exact wording!", (self.output / "es/index.html").read_text())
            self.assertEqual('const url="https://ocfproject.org/start/";',
                             (self.output / "pt-br/assets/local.js").read_text())
            pt = (self.output / "pt-br/index.html").read_text()
            self.assertNotIn("/ocf-website-staging/", pt)
            self.assertIn('data-service-worker="/ocf-smart-worker.mjs?v=live"', pt)
            self.assertNotIn('scope-1', pt)

    def test_wrong_digest_or_application_manifest_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.setup_tree(Path(tmp))
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                self.project(stage_digest="0" * 64)
            for name in rollout.RELEASE_INPUTS:
                with self.subTest(name=name):
                    original = (self.stage / name).read_bytes()
                    self.put(self.stage, name, "changed")
                    with self.assertRaisesRegex(ValueError, "contract differs: App input differs at " + name):
                        self.project()
                    self.assertFalse(self.output.exists())
                    (self.stage / name).unlink()
                    with self.assertRaisesRegex(ValueError, "contract differs: Missing app input " + name):
                        self.project()
                    self.assertFalse(self.output.exists())
                    (self.stage / name).write_bytes(original)

    def test_missing_noindex_or_reviewed_layout_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.setup_tree(Path(tmp))
            self.put(self.stage, "pt-br/index.html", sample("index.html", rollout.PT, True, False))
            with self.assertRaisesRegex(ValueError, "noindex"):
                self.project()
            self.put(self.stage, "pt-br/index.html", sample("index.html", rollout.PT, True))
            self.put(self.stage, rollout.CSS, "Changed CSS")
            with self.assertRaisesRegex(ValueError, "contract differs"):
                self.project()
            self.assertFalse(self.output.exists())

    def test_no_overwrite_existing_portuguese(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.setup_tree(Path(tmp))
            self.put(self.base, "pt-br/old.txt", "Don't lose this")
            with self.assertRaisesRegex(ValueError, "must not be overwritten"):
                self.project()

    def test_reject_partial_tree_and_forged_route_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.setup_tree(Path(tmp))
            (self.stage / "pt-br/index.html").unlink()
            with self.assertRaisesRegex(ValueError, "route inventory"):
                self.project()
            self.put(self.stage, "pt-br/index.html", sample("index.html", rollout.PT, True).replace(
                "/ocf-website-staging/pt-br/", "/ocf-website-staging/pt-br/wrong/", 1))
            with self.assertRaisesRegex(ValueError, "route targets"):
                self.project()
            self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
