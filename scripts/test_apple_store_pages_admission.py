"""Prove legal hold, exact immutable source text, links, and narrow overlay."""
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit
import json
import posixpath
import tempfile
import unittest

import apple_store_pages_admission as mod


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = []
        self.headings = []
        self.lang = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag in ("h1", "h2"):
            self.headings.append(tag)
        if tag in ("a", "link") and "href" in a:
            self.links.append(a["href"])


def fixture(root):
    baseline = root / "baseline"
    for locale, prefix in mod.PREFIX.items():
        for relative, content in (
            ("index.html", "<html>Home</html>"),
            ("get-involved/index.html", '<html><p id="feedback">Feedback</p></html>'),
            ("native-apps/index.html", "<html><article>Existing installers</article></html>"),
            ("privacy/index.html", "<html>Existing Android policy</html>"),
        ):
            dest = baseline / prefix / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
    icon = baseline / "assets/branding/ocf-app-icon-32.png"
    icon.parent.mkdir(parents=True)
    icon.write_bytes(b"synthetic non-image placeholder")
    before = mod.inventory(baseline)
    plan = mod.read_plan(mod.PLAN)
    # Exercise independent disabled/synthetic transitions even when the
    # reviewed real configuration is activated in a normal publication PR.
    plan.update(enabled=False, adoption=None, candidate_tree_sha256=None)
    plan["base"]["tree_sha256"] = mod.fingerprint(before)
    plan["base"]["files"] = len(before)
    proof = {"candidate_tree_sha256": plan["base"]["tree_sha256"], "total_files": len(before),
             "baseline_tree_sha256": "a" * 64, "scope": "non-deploying French exact-tree rehearsal"}
    fr = root / "synthetic-fr.json"
    fr.write_text(json.dumps({"enabled": True, "candidate_tree_sha256": plan["base"]["tree_sha256"], "baseline_tree_sha256": "a" * 64}), encoding="utf-8")
    return baseline, before, plan, proof, fr


class AppleStoreAdmissionTest(unittest.TestCase):
    def test_real_config_exact_copy_and_explicit_adoption(self):
        plan = mod.read_plan(mod.PLAN)
        if plan["enabled"]:
            adoption = mod.validate_adoption(plan["adoption"], plan)
            self.assertTrue(adoption["owner_approved"])
            self.assertEqual(len(plan["candidate_tree_sha256"]), 64)
            for (locale, kind), text in mod.documents(plan, adoption).items():
                self.assertIn(adoption["effective_date"], text)
                if adoption["scope"] == "prospective-apple-source":
                    self.assertIsNone(adoption["covered_version"])
                    self.assertIsNone(adoption["covered_build"])
                    self.assertIn(adoption["app_revision"], text)
        else:
            self.assertIsNone(plan["adoption"])
            self.assertIsNone(plan["candidate_tree_sha256"])
        original, facts = mod.load_copy(plan)
        docs = mod.documents(plan)
        self.assertEqual(len(docs), 8)
        for (locale, kind), doc in docs.items():
            # Every previously approved exact paragraph remains unmodified and ordered.
            current = doc.rstrip("\n").split("\n\n")
            saved = original[locale][kind].rstrip("\n").split("\n\n")
            self.assertEqual([part for part in current if part in saved], saved)
            self.assertIn(facts[locale]["pending"], doc)
            self.assertIn("Michael Ramsey", doc)
            self.assertIn("ocf-app@ocfproject.org", doc)
            if kind == "privacy":
                self.assertIn(facts[locale]["reminders"], doc)
                self.assertIn(facts[locale]["logs"], doc)
            else:
                self.assertIn(facts[locale]["recordingLanguage"], doc)

    def test_review_links_and_disabled_tree_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline, before, plan, proof, fr = fixture(root)
            with patch.object(mod, "FR_PLAN", fr):
                self.assertFalse(mod.apply(plan, baseline, proof)["enabled"])
                self.assertEqual(mod.inventory(baseline), before)
                review = root / "review"
                r = mod.review(plan, baseline, proof, review)
                self.assertFalse(r["production_authorized"])
                self.assertEqual(len(r["modified_existing_files"]), 4)
                self.assertEqual(len(r["added_pages"]), 8)
                self.assertEqual(r["unchanged_base_files"], len(before) - 4)
                paths = set(before) | set(r["modified_existing_files"]) | set(r["added_pages"])
                for locale in mod.PREFIX:
                    for kind in mod.KINDS:
                        path = mod.route(locale, kind)
                        raw = (review / "overlay" / path).read_text(encoding="utf-8")
                        self.assertIn("noindex,nofollow,noarchive", raw)
                        parser = Links()
                        parser.feed(raw)
                        self.assertEqual(parser.lang, locale)
                        self.assertEqual(parser.headings.count("h1"), 1)
                        self.assertEqual(len(parser.ids), len(set(parser.ids)))
                        for href in parser.links:
                            url = urlsplit(href)
                            if not url.scheme:
                                target = posixpath.normpath(posixpath.join(path.parent.as_posix(), url.path))
                                self.assertIn(target, paths, href)
                        self.assertTrue(any("apple-privacy" in h for h in parser.links))
                        self.assertTrue(any("apple-support" in h for h in parser.links))
                self.assertEqual(mod.inventory(baseline), before)
                with self.assertRaises(ValueError):
                    mod.review(plan, baseline, proof, review)

    def test_public_mode_fails_closed_and_exact_shape_uses_synthetic_fixture_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline, before, plan, proof, fr = fixture(root)
            with patch.object(mod, "FR_PLAN", fr):
                bad = deepcopy(plan)
                bad["enabled"] = True
                with self.assertRaises(ValueError):
                    mod.apply(bad, baseline, proof)
                # Synthetic test date/version, never persisted or used as actual adoption.
                adoption = {
                    "owner_approved": True, "effective_date": mod.datetime.now(mod.timezone.utc).date().isoformat(),
                    "initial_publication": True, "first_publication_receipt_sha256": None, "scope": "specific-public-apple-version",
                    "covered_version": "0.0.0", "covered_build": 1,
                    "app_release": "v0.1.0-alpha.1", "app_revision": "1" * 40,
                    "approved_draft_sha256": plan["approved_draft_sha256"],
                    "owner_facts_sha256": plan["owner_facts_sha256"],
                }
                with self.assertRaises(ValueError):
                    mod.validate_adoption({**adoption, "owner_approved": False}, plan)
                with self.assertRaises(ValueError):
                    mod.validate_adoption({**adoption, "owner_facts_sha256": "0" * 64}, plan)
                _, _, shaped = mod.overlay(plan, baseline, proof, adoption=adoption)
                bad.update(adoption=adoption, candidate_tree_sha256="0" * 64)
                with self.assertRaises(ValueError):
                    mod.apply(bad, baseline, proof)
                self.assertEqual(mod.inventory(baseline), before)
                bad["candidate_tree_sha256"] = shaped["candidate_tree_sha256"]
                wrong_date = {**bad, "adoption": {**adoption, "effective_date": "2000-01-01"}}
                with self.assertRaisesRegex(ValueError, "effective date"):
                    mod.apply(wrong_date, baseline, proof)
                self.assertEqual(mod.inventory(baseline), before)
                r = mod.apply(bad, baseline, proof)
                self.assertEqual(r["candidate_tree_sha256"], mod.fingerprint(mod.inventory(baseline)))
                self.assertEqual(len(mod.inventory(baseline)), len(before) + 8)
                for key, old in before.items():
                    if key not in r["modified_existing_files"]:
                        self.assertEqual(mod.inventory(baseline)[key], old)
                english = (baseline / "apple-privacy/index.html").read_text(encoding="utf-8")
                self.assertNotIn("REVIEW DRAFT", english)
                self.assertIn(adoption["effective_date"], english)
                self.assertNotIn("noindex", english)

    def test_prospective_source_does_not_claim_public_apple_version(self):
        plan = mod.read_plan(mod.PLAN)
        record = {
            "owner_approved": False, "effective_date": "2026-12-26",
            "initial_publication": True, "first_publication_receipt_sha256": None, "scope": "prospective-apple-source",
            "covered_version": None, "covered_build": None,
            "app_release": "v0.1.0-alpha.288",
            "app_revision": "84ff10cf85db1c53a77ba1861306bf9abd634d8d",
            "approved_draft_sha256": plan["approved_draft_sha256"],
            "owner_facts_sha256": plan["owner_facts_sha256"],
        }
        with self.assertRaises(ValueError):
            mod.validate_adoption(record, plan)
        mod.validate_adoption(record, plan, require_owner=False)
        docs = mod.documents(plan, record)
        _, facts = mod.load_copy(plan)
        for (locale, kind), text in docs.items():
            self.assertIn(facts[locale]["sourceQualifier"], text)
            self.assertIn(record["app_revision"], text)
            self.assertIn("2026-12-26", text)
            self.assertNotIn(facts[locale]["covered"] + ":**", text)
        for bad in ({**record, "covered_version": "0.1.0"}, {**record, "app_revision": "0" * 40}):
            with self.assertRaises(ValueError):
                mod.validate_adoption(bad, plan, require_owner=False)

    def test_subsequent_verified_installer_update_keeps_adopted_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            baseline, before, plan, proof, fr = fixture(Path(tmp))
            adoption = {
                "owner_approved": True, "effective_date": "2000-01-01",
                "initial_publication": False, "first_publication_receipt_sha256": "9" * 64,
                "scope": "prospective-apple-source", "covered_version": None, "covered_build": None,
                "app_release": "v0.1.0-alpha.288", "app_revision": "84ff10cf85db1c53a77ba1861306bf9abd634d8d",
                "approved_draft_sha256": plan["approved_draft_sha256"],
                "owner_facts_sha256": plan["owner_facts_sha256"],
            }
            initial = {**adoption, "initial_publication": True, "first_publication_receipt_sha256": None}
            with patch.object(mod, "FR_PLAN", fr):
                _, _, first = mod.overlay(plan, baseline, proof, adoption=initial)
            public = {
                name: {"route": "/" + name.removesuffix("index.html"), "status": 200, "sha256": sha}
                for name, sha in (first["added_pages"] | first["modified_existing_files"]).items()
            }
            for prefix in mod.PREFIX.values():
                for kind in ("privacy", "get-involved"):
                    name = ((Path(prefix) if prefix else Path()) / kind / "index.html").as_posix()
                    public[name] = {"route": "/" + name.removesuffix("index.html"), "status": 200, "sha256": before[name]}
            record = {
                "schema": 1, "status": "ACTUAL_APPLE_POLICY_SUPPORT_FIRST_PUBLICATION_VERIFIED",
                "website_source": "1" * 40, "pages_run": 1, "pages_attempt": 1, "deploy_job": 2,
                "apple_proof_artifact_id": 3, "apple_pages_artifact_id": 4, "apple_proof_sha256": "2" * 64,
                "deploy_completed_at": "2000-01-01T00:00:00Z", "readback_utc": "2000-01-01T00:00:01+00:00",
                "adoption": initial, "base_tree_sha256": first["base_tree_sha256"],
                "candidate_tree_sha256": first["candidate_tree_sha256"], "base_files": first["base_files"],
                "candidate_files": first["candidate_files"], "unchanged_base_files": first["unchanged_base_files"],
                "added_pages": first["added_pages"], "modified_existing_files": first["modified_existing_files"],
                "public_readback": public, "chinese_root_status": 404,
            }
            first_receipt = Path(tmp) / "synthetic-first-publication.json"
            first_receipt.write_bytes(json.dumps(record, sort_keys=True).encode("utf-8"))
            adoption["first_publication_receipt_sha256"] = mod.digest(first_receipt.read_bytes())
            plan.update(enabled=True, adoption=adoption, candidate_tree_sha256=first["candidate_tree_sha256"])
            # A later ordinary installer release changes the actual base, not Apple adoption.
            f = baseline / "native-apps/index.html"
            f.write_text("<html><article>New installer links</article></html>", encoding="utf-8")
            current = mod.inventory(baseline)
            proof["candidate_tree_sha256"] = mod.fingerprint(current)
            fr.write_text(json.dumps({"enabled": True, "candidate_tree_sha256": proof["candidate_tree_sha256"],
                                      "baseline_tree_sha256": proof["baseline_tree_sha256"]}), encoding="utf-8")
            with patch.object(mod, "FR_PLAN", fr), patch.object(mod, "FIRST_PUBLICATION", first_receipt):
                with self.assertRaises(ValueError):
                    mod.apply({**plan, "adoption": {**adoption, "first_publication_receipt_sha256": "9" * 64}}, baseline, proof)
                self.assertEqual(mod.inventory(baseline), current)
                # Even a recomputed hash cannot authorize a false public readback.
                exact_receipt = first_receipt.read_bytes()
                tampered = json.loads(exact_receipt)
                route_name = next(iter(tampered["added_pages"]))
                tampered["public_readback"][route_name]["status"] = 404
                first_receipt.write_bytes(json.dumps(tampered, sort_keys=True).encode("utf-8"))
                with self.assertRaises(ValueError):
                    mod.apply({**plan, "adoption": {**adoption, "first_publication_receipt_sha256": mod.digest(first_receipt.read_bytes())}}, baseline, proof)
                self.assertEqual(mod.inventory(baseline), current)
                first_receipt.write_bytes(exact_receipt)
                r = mod.apply(plan, baseline, proof)
            self.assertNotEqual(r["candidate_tree_sha256"], plan["candidate_tree_sha256"])
            self.assertEqual(mod.fingerprint(mod.inventory(baseline)), r["candidate_tree_sha256"])
            self.assertIn("New installer links", f.read_text(encoding="utf-8"))
            self.assertIn("2000-01-01", (baseline / "apple-privacy/index.html").read_text(encoding="utf-8"))
            for name, old in current.items():
                if name not in r["modified_existing_files"]:
                    self.assertEqual(mod.inventory(baseline)[name], old)

    def test_workflow_separate_artifacts_date_and_draft_guards(self):
        import yaml

        workflow = yaml.safe_load((mod.ROOT / ".github/workflows/pages.yml").read_bytes())
        base, fr, deploy = (workflow["jobs"][name] for name in ("validate", "validate-french", "deploy"))
        plan, = [s for s in base["steps"] if s.get("id") == "apple-plan"]
        self.assertEqual(plan["run"], 'python scripts/apple_store_pages_admission.py plan >> "$GITHUB_OUTPUT"')
        self.assertEqual(base["outputs"]["apple-enabled"], "${{ steps.apple-plan.outputs.enabled }}")
        combined, = [s for s in base["steps"] if s.get("name") == "Require verified French base and reject unreviewed dual activation"]
        self.assertEqual(combined["if"], "steps.apple-plan.outputs.enabled == 'true'")
        self.assertIn("zh-hans-pages-rollout.json", combined["run"])
        self.assertIn('test "$FRENCH_ENABLED" = true', combined["run"])
        original_index = next(i for i,s in enumerate(fr["steps"]) if s.get("id") == "fr-pages-artifact")
        apple_index = next(i for i,s in enumerate(fr["steps"]) if s.get("id") == "apple-pages-artifact")
        self.assertLess(original_index, apple_index)
        self.assertEqual(fr["steps"][original_index]["with"]["name"], "github-pages-with-french")
        self.assertEqual(fr["steps"][apple_index]["with"]["name"], "github-pages-with-apple")
        self.assertEqual(fr["steps"][apple_index]["if"], "needs.validate.outputs.apple-enabled == 'true'")
        source, = [s for s in fr["steps"] if s.get("name") == "Verify independently reviewed Apple source revision and release tag"]
        self.assertIn('git -C verified-fr-app fetch --no-tags origin "refs/tags/$APPLE_APP_RELEASE"', source["run"])
        self.assertIn('git -C verified-fr-app merge-base --is-ancestor "$APPLE_APP_REVISION" origin/main', source["run"])
        compose, = [s for s in fr["steps"] if s.get("name") == "Compose the exact separate Apple support/privacy artifact"]
        self.assertIn('scripts/apple_store_pages_admission.py apply', compose["run"])
        self.assertIn('fr-rehearsal/receipt.json', compose["run"])
        self.assertIn("production_authorized", compose["run"])
        self.assertIn('node scripts/test_apple_store_pages_browser.cjs "$RUNNER_TEMP/fr-rehearsal/deployment-shaped"', compose["run"])
        date_step, = [s for s in deploy["steps"] if s.get("name") == "Verify initial Apple policy date immediately before deployment"]
        self.assertEqual(date_step["if"], "needs.validate.outputs.apple-enabled == 'true' && needs.validate.outputs.apple-initial-publication == 'true'")
        self.assertEqual(date_step["run"], 'test "$EFFECTIVE_DATE" = "$(date -u +%F)"')
        self.assertIn("github.ref == 'refs/heads/main'", deploy["if"])
        self.assertIn("github.event_name != 'pull_request'", deploy["if"])

    def test_wrong_base_or_wrong_proof_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline, before, plan, proof, fr = fixture(root)
            with patch.object(mod, "FR_PLAN", fr):
                with self.assertRaises(ValueError):
                    mod.apply(plan, baseline, {**proof, "candidate_tree_sha256": "0" * 64})
                (baseline / "privacy/index.html").write_text("Changed Android", encoding="utf-8")
                with self.assertRaises(ValueError):
                    mod.apply(plan, baseline, proof)


if __name__ == "__main__":
    unittest.main()
