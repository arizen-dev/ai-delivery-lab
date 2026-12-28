import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import journey
import skills


class Journey(unittest.TestCase):
    def test_delivery_and_selective_rollback(self):
        with patch.object(skills, "deploy", wraps=skills.deploy) as deploy:
            result = journey.run()
        self.assertEqual(
            [call.args[1:3] for call in deploy.call_args_list],
            [("blue", "v2"), ("coral", "v2"), ("blue", "v1")],
        )
        self.assertEqual(result["applied_pins"], {"blue": "v2", "coral": "v2"})
        for name in ("blue", "coral"):
            row = result["releases"][name]
            self.assertEqual(row["frozen_p1"], "ALLOW")
            for key in ("fresh_p2", "security_scan_only", "renewed_without_scan"):
                self.assertEqual(row[key], "HOLD")
            self.assertEqual(row["delivery"], "ALLOW")
            self.assertEqual(
                row["receipt"],
                {
                    "team": name,
                    "version": "v2",
                    "digest": "810239a9ad5d329dff2da2133303038e0eadf24e4e684b77dc37d8e08159f064",
                },
            )
        rollback = result["rollback"]
        self.assertEqual(
            rollback["by_team"]["blue"]["reverses"],
            result["releases"]["blue"]["receipt"],
        )
        self.assertEqual(
            rollback["shared_revert_if_chosen"], {"blue": "v1", "coral": "v1"}
        )
        self.assertEqual(rollback["selective"], {"blue": "v1", "coral": "v2"})
        self.assertEqual(deploy.call_args.args[0], rollback["selective"])

    def test_changed_build_and_missing_control_cannot_expand(self):
        changed = skills.bundle("v2")
        changed["skill-01.txt"] += b"!"
        for inputs in (
            {"builds": {"blue": changed}},
            {"controls": {"blue": journey.CHECKS}},
        ):
            with self.subTest(field=next(iter(inputs))):
                result = journey.run(**inputs)
                blue = result["releases"]["blue"]
                self.assertEqual(blue["delivery"], "HOLD")
                self.assertNotIn("receipt", blue)
                self.assertNotIn("blue", result["expansion"])
                self.assertIsNone(result["rollback"])
                self.assertEqual(result["final_pins"], {"blue": "v1", "coral": "v2"})
                self.assertEqual(result["expansion"]["coral"]["decision"], "CONTINUE")

    def test_missing_review_cost_only(self):
        def cli(*args):
            script = Path(__file__).with_name("journey.py")
            return json.loads(
                subprocess.check_output([sys.executable, "-ESB", script, *args])
            )

        clean, missing = cli(), cli("--missing-review")
        for key in ("releases", "applied_pins", "rollback", "final_pins"):
            self.assertEqual(clean[key], missing[key])
        self.assertEqual(set(clean["expansion"]), {"blue", "coral"})
        blue = clean["expansion"]["blue"]
        self.assertEqual(blue, missing["expansion"]["blue"])
        self.assertEqual(blue["decision"], "STOP")
        self.assertEqual(blue["ai"]["accepted"], 88)
        self.assertEqual(blue["ai"]["cents_per_accepted"], 1000)
        coral = clean["expansion"]["coral"]
        self.assertEqual(coral["decision"], "CONTINUE")
        self.assertEqual(coral["ai"]["cents_per_accepted"], 900)
        review = missing["expansion"]["coral"]
        self.assertEqual(review["decision"], "REVIEW")
        self.assertEqual(review["reasons"], ["missing ai.review_cents"])
        self.assertIsNone(review["ai"]["cents_per_accepted"])
        self.assertIn("Finance", review["next"])

    def test_exact_coral_threshold_and_both_rollbacks(self):
        script = Path(__file__).with_name("journey.py")
        for cents, decision, pin in (
            (0, "CONTINUE", "v2"),
            (27200, "CONTINUE", "v2"),
            (27201, "STOP", "v1"),
        ):
            with self.subTest(cents=cents):
                result = json.loads(
                    subprocess.check_output(
                        [
                            sys.executable,
                            "-ESB",
                            script,
                            "--coral-review-cents",
                            str(cents),
                        ]
                    )
                )
                coral = result["expansion"]["coral"]
                self.assertEqual(coral["decision"], decision)
                self.assertEqual(coral["ai"]["total_cents"], 64800 + cents)
                self.assertEqual(result["final_pins"], {"blue": "v1", "coral": pin})
                stopped = {"blue", "coral"} if pin == "v1" else {"blue"}
                self.assertEqual(set(result["rollback"]["by_team"]), stopped)
                for name in stopped:
                    self.check_receipts(result, name)

    def check_receipts(self, result, name):
        action = result["rollback"]["by_team"][name]
        self.assertEqual(action["reverses"], result["releases"][name]["receipt"])
        self.assertEqual(action["reverses"]["version"], "v2")
        self.assertEqual(
            action["receipt"],
            {
                "team": name,
                "version": "v1",
                "digest": "4402925f169156390ecaf97d58cce0d590c04abcc76c38758c83cc9d04de422d",
            },
        )
        self.assertEqual(action["reasons"], result["expansion"][name]["reasons"])

    def test_scenario_can_stop_only_coral(self):
        rows = list(journey.pilot.scenario())
        by_team = {row["unit"]: row for row in rows}
        by_team["blue"]["ai"]["accepted"] = 91
        by_team["coral"]["ai"]["review_cents"] = 27201
        with (
            patch.object(journey.pilot, "scenario", return_value=rows),
            patch.object(skills, "deploy", wraps=skills.deploy) as deploy,
        ):
            result = journey.run()
        self.assertEqual(
            [c.args[1:3] for c in deploy.call_args_list],
            [("blue", "v2"), ("coral", "v2"), ("coral", "v1")],
        )
        self.assertEqual(result["applied_pins"], {"blue": "v2", "coral": "v2"})
        self.assertEqual(result["final_pins"], {"blue": "v2", "coral": "v1"})
        self.assertEqual(result["expansion"]["blue"]["decision"], "CONTINUE")
        self.assertEqual(set(result["rollback"]["by_team"]), {"coral"})
        self.check_receipts(result, "coral")
        coral = result["expansion"]["coral"]
        self.assertEqual(coral["reasons"], ["higher cost per acceptance"])
        self.assertIn("higher cost per acceptance", coral["next"])
        self.assertNotIn("lost acceptances", coral["next"])

    def test_invalid_review_options(self):
        script = Path(__file__).with_name("journey.py")
        for args in (["-1"], ["0", "--missing-review"]):
            result = subprocess.run(
                [sys.executable, "-ESB", script, "--coral-review-cents", *args],
                capture_output=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                journey.run(coral_review_cents=value)
        with self.assertRaises(ValueError):
            journey.run(missing_review=True, coral_review_cents=0)

    def test_approval_from_another_team_cannot_authorize_identical_bytes(self):
        from dataclasses import replace

        real = journey.policy.decide
        approvals = {}

        def borrow(task, repo, build, controls, policy):
            if policy.approval.revision == "p2" and "security-scan" in controls:
                approvals[task.team] = policy.approval
                if task.team == "coral":
                    self.assertEqual(approvals["blue"].digest, policy.approval.digest)
                    policy = replace(policy, approval=approvals["blue"])
            return real(task, repo, build, controls, policy)

        with patch.object(journey.policy, "decide", borrow):
            result = journey.run()
        self.assertEqual(result["applied_pins"], {"blue": "v2", "coral": "v1"})
        coral = result["releases"]["coral"]
        self.assertEqual(coral["delivery"], "HOLD")
        self.assertNotIn("receipt", coral)
        self.assertNotIn("coral", result["expansion"])

    def test_summary_exposes_effect_and_unknown_cost(self):
        script = Path(__file__).with_name("journey.py")
        for options, expected in [
            ([], "82800 cents | CONTINUE | v2 -> v2"),
            (["--missing-review"], "unknown | REVIEW | v2 -> v2"),
            (["--coral-review-cents", "27201"], "92001 cents | STOP | v2 -> v1"),
        ]:
            text = subprocess.check_output(
                [sys.executable, "-ESB", script, "--summary", *options], text=True
            )
            self.assertIn("88 accepted | 88000 cents | STOP | v2 -> v1", text)
            self.assertIn("92 accepted | " + expected, text)
