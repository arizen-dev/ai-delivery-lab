import unittest

import skills
from pilot import scenario
from rollout import decide


class Pilot(unittest.TestCase):
    def test_usage_winner_is_unsafe_to_expand(self):
        rows = list(scenario())
        self.assertEqual(max(rows, key=lambda x: x["used"])["unit"], "blue")
        self.assertEqual(
            {row["unit"]: decide(row)["decision"] for row in rows},
            {"blue": "STOP", "coral": "CONTINUE", "jade": "REVIEW", "violet": "STOP"},
        )
        self.assertEqual(decide(rows[0])["ai"]["cents_per_accepted"], 1000)
        self.assertIsNone(decide(rows[2])["ai"]["cents_per_accepted"])
        self.assertEqual(decide(rows[3])["reasons"], ["ai safety incident"])

    def test_one_factor_reversal(self):
        blue = next(scenario())
        blue["ai"]["accepted"] = 91
        self.assertEqual(decide(blue)["decision"], "CONTINUE")
        blue["approved"] = None
        self.assertEqual(decide(blue)["decision"], "REVIEW")

    def test_separate_rollback_choice(self):
        _, (_, _, prior), (_, global_revert, scoped) = skills.compare()
        self.assertEqual({k for k in prior if scoped[k] != prior[k]}, {"blue"})
        self.assertEqual(
            {k for k in prior if global_revert[k] != prior[k]},
            {"blue", "coral", "jade", "violet"},
        )
