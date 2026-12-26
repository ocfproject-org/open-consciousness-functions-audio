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


    def test_all_new_production_steps_are_conditioned_and_deploy_remains_main_only(self):
        import yaml

        workflow = yaml.safe_load((ROOT / ".github/workflows/pages.yml").read_bytes())
        rehearsal = yaml.safe_load((ROOT / ".github/workflows/fr-pages-rehearsal.yml").read_bytes())
        # Both exact-tree builds must use the supported pinned system lxml/libxml.
        self.assertEqual(workflow["jobs"]["validate"]["runs-on"], "ubuntu-24.04")
        self.assertEqual(rehearsal["jobs"]["private-rehearsal"]["runs-on"], "ubuntu-24.04")
        steps = workflow["jobs"]["validate"]["steps"]
        start, = [i for i, step in enumerate(steps) if step.get("id") == "fr-plan"]
        end, = [i for i, step in enumerate(steps) if step.get("id") == "selected-pages"]
        for step in steps[start + 1:end]:
            self.assertIn("steps.fr-plan.outputs.enabled == 'true'", step.get("if", ""))
        selector = steps[end]
        self.assertIn('if [[ "$FR_ENABLED" == true ]]; then', selector["run"])
        self.assertIn("github-pages-with-french", selector["run"])
        self.assertEqual(workflow["jobs"]["deploy"]["if"],
                         "github.ref == 'refs/heads/main' && github.event_name != 'pull_request'")
