"""Offline fail-closed tests for the separate zh-Hans product admission."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from zh_hans_pages_rollout import read
from verify_zh_hans_payload import validate_installed
from verify_zh_hans_exact_pages import verify_candidate

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/localization/zh-hans-pages-rehearsal.json"
ROLLOUT = ROOT / "docs/localization/zh-hans-pages-rollout.json"


class ZhHansPagesRolloutTest(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(PLAN.read_bytes())
        self.rollout = json.loads(ROLLOUT.read_bytes())

    def check(self, plan, rollout):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = (json.dumps(plan, ensure_ascii=False) + "\n").encode()
            (root / "plan.json").write_bytes(raw)
            y = deepcopy(rollout)
            y["rehearsal_plan_sha256"] = sha256(raw).hexdigest()
            (root / "rollout.json").write_text(json.dumps(y), encoding="utf-8")
            return read(root / "rollout.json", root / "plan.json")

    def test_review_default_remains_disabled(self):
        d = read(ROLLOUT, PLAN)
        self.assertEqual(d["enabled"], "false")
        self.assertEqual(d["app"], "")
        self.assertEqual(d["baseline"], self.plan["baseline"]["tree_sha256"])
        self.assertEqual(d["candidate"], self.plan["candidate"]["tree_sha256"])
        locales = json.loads((ROOT / "docs/localization/website-locales.json").read_bytes())
        zh = next(row for row in locales["locales"] if row["tag"] == "zh-Hans")
        self.assertEqual(zh["status"], "planned")

    def test_raw_plan_pin_survives_windows_checkout_and_rejects_crlf_tampering(self):
        # Use Git's actual checkout conversion, not an encoding/hash shortcut.
        # The pinned blobs must stay LF even when core.autocrlf is true.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [p.relative_to(ROOT).as_posix() for p in (PLAN, ROLLOUT)]
            subprocess.run(["git", "-c", "core.autocrlf=true", "checkout-index",
                            "--prefix=" + root.as_posix() + "/", "--", *paths],
                           cwd=ROOT, check=True)
            plan, rollout = (root / p for p in paths)
            self.assertEqual(plan.read_bytes(), PLAN.read_bytes())
            self.assertEqual(rollout.read_bytes(), ROLLOUT.read_bytes())
            self.assertNotIn(b"\r\n", plan.read_bytes())
            self.assertEqual(read(rollout, plan)["enabled"], "false")
            # A semantically equivalent but byte-altered plan is still rejected.
            plan.write_bytes(plan.read_bytes().replace(b"\n", b"\r\n"))
            with self.assertRaisesRegex(ValueError, "independently reviewed rehearsal"):
                read(rollout, plan)

    def test_cannot_enable_without_actual_downstream_release(self):
        rollout = deepcopy(self.rollout)
        rollout["enabled"] = True
        with self.assertRaisesRegex(ValueError, "admitted downstream App release"):
            self.check(self.plan, rollout)

    def test_cannot_change_locale_or_partial_payload(self):
        p = deepcopy(self.plan)
        p["locale"]["traditional_fallback"] = False
        with self.assertRaisesRegex(ValueError, "routing contract"):
            self.check(p, self.rollout)
        p = deepcopy(self.plan)
        p["source"]["payload"].pop("assets/practice/affirmations-zh-Hans.json")
        with self.assertRaisesRegex(ValueError, "payload inventory"):
            self.check(p, self.rollout)
        p = deepcopy(self.plan)
        p["candidate"]["zh_hans_routes"] = 88
        with self.assertRaisesRegex(ValueError, "route/file scope"):
            self.check(p, self.rollout)

    def test_stale_exact_pin_rejected(self):
        r = deepcopy(self.rollout)
        r["baseline_tree_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "tree pins changed"):
            self.check(self.plan, r)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "baseline").mkdir()
            (root / "candidate").mkdir()
            (root / "proof.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "four-language rollback"):
                verify_candidate(self.plan, root / "baseline", root / "proof.json", root / "candidate")

    def test_workflow_same_run_and_no_failed_overlay_fallback(self):
        import yaml
        workflow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_bytes())
        jobs = workflow["jobs"]
        zh = jobs["validate-zh-hans"]
        self.assertEqual(zh["needs"], ["validate", "validate-french"])
        self.assertIn("needs.validate.outputs.zh-hans-enabled == 'true'", zh["if"])
        self.assertIn("needs.validate-french.result == 'success'", zh["if"])
        downloads = [s["with"]["artifact-ids"] for s in zh["steps"]
                     if s.get("uses") == "actions/download-artifact@v4"]
        self.assertEqual(downloads, [
            "${{ needs.validate-french.outputs.pages-artifact-id }}",
            "${{ needs.validate-french.outputs.pages-proof-id }}",
        ])
        guard = next(s for s in zh["steps"] if s.get("name") == "Require exact same-run four-language artifacts and source")
        self.assertIn('test "$BASE_SHA" = "$GITHUB_SHA"', guard["run"])
        self.assertIn('test "$BASE_RUN" = "$GITHUB_RUN_ID"', guard["run"])
        self.assertIn('test "$(git rev-parse HEAD)" = "$GITHUB_SHA"', guard["run"])
        pins = next(s for s in zh["steps"] if s.get("name") == "Require exact admitted source pins on protected main and real App release tag")
        for repo, pin in (("core", "CORE_SHA"), ("audio", "AUDIO_SHA"), ("app", "APP_SHA")):
            self.assertIn(f'git -C verified-zh-{repo} merge-base --is-ancestor "${pin}" origin/main', pins["run"])
        self.assertIn('FETCH_HEAD^{commit}', pins["run"])
        deploy = jobs["deploy"]
        self.assertIn("needs.validate-zh-hans.result == 'success'", deploy["if"])
        self.assertIn("needs.validate.outputs.zh-hans-enabled == 'false' && needs.validate-zh-hans.result == 'skipped'", deploy["if"])
        self.assertIn("needs.validate-zh-hans.outputs.pages-artifact-id != ''", deploy["if"])
        self.assertEqual(zh["outputs"]["pages-artifact-id"], "${{ steps.zh-pages-artifact.outputs.artifact_id }}")

    def test_provisional_or_incomplete_installed_evidence_rejected(self):
        expected = {"revision": "a" * 40, "version": "0.1.0-alpha.288", "build": 288}
        installed = {"schema": 1, "status": "provisional-text",
                     "app_revision": expected["revision"],
                     "version_name": expected["version"], "version_code": expected["build"],
                     "locale": "zh-Hans", "production_authorized": False, "passed": True}
        with self.assertRaisesRegex(ValueError, "provisional or fixture"):
            validate_installed(installed, expected)
        installed.update(status="installed-artifact-verified", production_authorized=True)
        with self.assertRaisesRegex(ValueError, "actual Preview and Google Play"):
            validate_installed(installed, expected)
        # Test fixture only; the real product driver additionally verifies
        # the exact root-reviewed receipt hash, App release and package stage.
        pkg = {"channel": "preview", "package": "test-preview", "sha256": "b" * 64,
               "native_receipt_sha256": "c" * 64, "device": "test device",
               "locale": "zh-Hans", "passed": True, "existing_locale_parity": True,
               "original_recording_preserved": True}
        installed["installed_packages"] = [pkg, dict(pkg, channel="preview")]
        with self.assertRaisesRegex(ValueError, "Matching Preview and Play"):
            validate_installed(installed, expected)
        installed["installed_packages"][1] = dict(pkg, channel="google-play",
                                                  original_recording_preserved=False)
        with self.assertRaisesRegex(ValueError, "Installed artifacts"):
            validate_installed(installed, expected)


if __name__ == "__main__":
    unittest.main()
