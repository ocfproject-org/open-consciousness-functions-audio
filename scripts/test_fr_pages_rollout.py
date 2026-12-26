"""The French deployment flag is independent of the non-deploying proof."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fr_pages_rollout import read

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/localization/fr-pages-rehearsal.json"
ROLLOUT = ROOT / "docs/localization/fr-pages-rollout.json"


class FrenchPagesRolloutTest(unittest.TestCase):
    def test_current_rollout_matches_exact_rehearsal(self):
        result = read(ROLLOUT, PLAN)
        self.assertIn(result["enabled"], ("true", "false"))
        self.assertEqual(len(result["core"]), 40)
        self.assertEqual(len(result["candidate"]), 64)

    def test_unmatched_activation_pins_and_nonboolean_flag_fail(self):
        current = json.loads(ROLLOUT.read_bytes())
        with TemporaryDirectory() as scratch:
            changed = Path(scratch) / "plan.json"
            for edit in ({"enabled": "false"}, {"candidate_tree_sha256": "0" * 64},
                         {"rehearsal_plan_sha256": "0" * 64}, {"baseline_tree_sha256": "0" * 64}):
                changed.write_text(json.dumps(current | edit), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read(changed, PLAN)

    def test_rehearsal_cannot_be_converted_to_activation_by_its_own_flag(self):
        with TemporaryDirectory() as scratch:
            changed = Path(scratch) / "rehearsal.json"
            plan = json.loads(PLAN.read_bytes())
            changed.write_text(json.dumps(plan | {"enabled": True}), encoding="utf-8")
            with self.assertRaises(ValueError):
                read(ROLLOUT, changed)


    def test_split_producers_are_pinned_and_handoff_uses_same_run_artifact_ids(self):
        import yaml

        workflow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_bytes())
        rehearsal = yaml.safe_load((ROOT / ".github/workflows/fr-pages-rehearsal.yml").read_bytes())
        base, fr = (workflow["jobs"][key] for key in ("validate", "validate-french"))
        # Existing baseline bytes were generated on 26.04; French HTML needs the
        # system lxml/libxml pinned and reproduced on 24.04.
        self.assertEqual(base["runs-on"], "ubuntu-26.04")
        self.assertEqual(fr["runs-on"], "ubuntu-24.04")
        self.assertEqual(rehearsal["jobs"]["private-rehearsal"]["runs-on"], "ubuntu-24.04")
        self.assertEqual(fr["needs"], "validate")
        self.assertEqual(fr["if"],
                         "needs.validate.result == 'success' && needs.validate.outputs.french-enabled == 'true'")
        outputs = base["outputs"]
        self.assertEqual(outputs["source-sha"], "${{ github.sha }}")
        self.assertEqual(outputs["source-run"], "${{ github.run_id }}")
        self.assertEqual(outputs["native-artifact-id"], "${{ steps.native-apps-artifact.outputs.artifact_id }}")
        self.assertEqual(outputs["native-proof-id"], "${{ steps.native-apps-proof.outputs.artifact-id }}")
        native, = [step for step in base["steps"] if step.get("id") == "native-apps-artifact"]
        self.assertEqual(native["with"]["name"], "github-pages-with-native-apps")
        proof, = [step for step in base["steps"] if step.get("id") == "native-apps-proof"]
        self.assertEqual(proof["with"]["name"], "native-apps-proof")
        downloads = [step["with"] for step in fr["steps"] if step.get("uses") == "actions/download-artifact@v4"]
        self.assertEqual([step["artifact-ids"] for step in downloads], [
            "${{ needs.validate.outputs.native-artifact-id }}", "${{ needs.validate.outputs.native-proof-id }}"])
        for download in downloads:
            self.assertNotIn("run-id", download)
            self.assertNotIn("repository", download)
            self.assertNotIn("github-token", download)
        guard, = [step for step in fr["steps"] if step.get("name") == "Require the same-run verified installer artifacts and exact source"]
        self.assertIn('test "$BASE_SHA" = "$GITHUB_SHA"', guard["run"])
        self.assertIn('test "$BASE_RUN" = "$GITHUB_RUN_ID"', guard["run"])
        self.assertIn('test "$(git rev-parse HEAD)" = "$GITHUB_SHA"', guard["run"])
        source, = [step for step in fr["steps"] if step.get("name") == "Require the French Core and App source pins on their protected main branches"]
        self.assertIn('git -C verified-fr-core merge-base --is-ancestor "$CORE_SHA" origin/main', source["run"])
        self.assertIn('git -C verified-fr-app merge-base --is-ancestor "$APP_SHA" origin/main', source["run"])
        self.assertIn('git -C verified-fr-app fetch --no-tags origin "refs/tags/v$STAGE_VERSION"', source["run"])
        self.assertIn("FETCH_HEAD^{commit}", source["run"])
        self.assertIn(')" = "$APP_SHA"', source["run"])
        install, = [step for step in fr["steps"] if step.get("name") == "Install exact French projection dependencies and prepare pinned text source"]
        self.assertIn("assert etree.LXML_VERSION == (5, 2, 1, 0)", install["run"])
        self.assertIn("assert etree.LIBXML_VERSION == (2, 9, 14)", install["run"])
        self.assertIn("npx playwright install --with-deps chromium", install["run"])
        unpack, = [step for step in fr["steps"] if step.get("name") == "Unpack the exact same-run native-apps artifact and proof"]
        self.assertIn("scripts/pt_br_pages_admission.py unpack", unpack["run"])
        compose, = [step for step in fr["steps"] if step.get("name") == "Compose and verify the exact French Pages artifact"]
        self.assertIn("scripts/rehearse_fr_official_pages.sh", compose["run"])
        self.assertIn('"$RUNNER_TEMP/native-apps-site" "$RUNNER_TEMP/native-apps-proof.json"', compose["run"])

    def test_deploy_requires_enabled_french_success_or_explicit_disabled_native_rollback(self):
        import yaml

        workflow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_bytes())
        deploy = workflow["jobs"]["deploy"]
        self.assertEqual(deploy["needs"], ["validate", "validate-french"])
        self.assertEqual(deploy["if"],
            "always() && github.ref == 'refs/heads/main' && github.event_name != 'pull_request' && "
            "needs.validate.result == 'success' && needs.validate.outputs.pages-artifact == 'github-pages-with-native-apps' && "
            "((needs.validate.outputs.french-enabled == 'true' && needs.validate-french.result == 'success' && "
            "needs.validate-french.outputs.pages-artifact == 'github-pages-with-french' && needs.validate-french.outputs.pages-artifact-id != '') || "
            "(needs.validate.outputs.french-enabled == 'false' && needs.validate-french.result == 'skipped')) && "
            "((needs.validate.outputs.apple-enabled == 'true' && needs.validate.outputs.french-enabled == 'true' && "
            "needs.validate-french.result == 'success' && needs.validate-french.outputs.apple-pages-artifact == 'github-pages-with-apple' && "
            "needs.validate-french.outputs.apple-pages-artifact-id != '' && needs.validate-french.outputs.apple-pages-proof-id != '') || "
            "(needs.validate.outputs.apple-enabled == 'false' && needs.validate-french.outputs.apple-pages-artifact-id == ''))")
        artifact, = [step for step in deploy["steps"] if step.get("uses") == "actions/deploy-pages@v4"]
        self.assertEqual(artifact["with"]["artifact_name"],
                         "${{ needs.validate.outputs.apple-enabled == 'true' && needs.validate-french.outputs.apple-pages-artifact || (needs.validate.outputs.french-enabled == 'true' && needs.validate-french.outputs.pages-artifact || needs.validate.outputs.pages-artifact) }}")
        fr = workflow["jobs"]["validate-french"]
        self.assertEqual(fr["outputs"]["pages-artifact-id"], "${{ steps.fr-pages-artifact.outputs.artifact_id }}")
        artifact, = [step for step in fr["steps"] if step.get("id") == "fr-pages-artifact"]
        self.assertEqual(artifact["with"]["name"], "github-pages-with-french")
        selector, = [step for step in fr["steps"] if step.get("id") == "fr-selected-pages"]
        self.assertIn('[[ "$ARTIFACT_ID" =~ ^[1-9][0-9]*$ ]]', selector["run"])
