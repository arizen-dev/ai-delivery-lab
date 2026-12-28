import unittest

from feature import STABLE, TRIAL, evaluate


class FeatureCheck(unittest.TestCase):
    def test_equal_totals_can_hide_a_lost_referral(self):
        self.assertEqual(evaluate(STABLE), ("KEEP STABLE", 2, [], []))
        self.assertEqual(evaluate(TRIAL), ("HOLD", 2, ["address"], ["refund"]))
        fixed = {**TRIAL, "refund": "refer"}
        self.assertEqual(evaluate(fixed), ("LIMITED TRIAL", 3, ["address"], []))
        self.assertEqual(evaluate({**fixed, "hours": "refer"})[0], "HOLD")

    def test_no_invented_outcome(self):
        for run in (
            None,
            {"hours": "answer"},
            {**TRIAL, "extra": "refer"},
            {**TRIAL, "refund": None},
            {**TRIAL, "refund": "maybe"},
        ):
            self.assertEqual(evaluate(run)[:2], ("REVIEW", None))
