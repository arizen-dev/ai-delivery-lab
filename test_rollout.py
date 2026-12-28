import unittest
from copy import deepcopy
from fractions import Fraction

from rollout import PILOTS, decide


class RolloutTests(unittest.TestCase):
    def setUp(self):
        self.row = deepcopy(PILOTS[0])

    def test_decisions_are_per_workflow(self):
        self.assertEqual(len({p["unit"] for p in PILOTS}), 3)
        self.assertEqual(
            [decide(p)["decision"] for p in PILOTS],
            ["CONTINUE", "STOP", "REVIEW", "STOP"],
        )

    def test_high_use_and_lower_direct_cost_mask_regression(self):
        row = PILOTS[1]
        self.assertEqual(Fraction(row["used"], row["eligible"]), Fraction(98, 100))
        self.assertLess(row["ai"]["direct_cents"], row["baseline"]["direct_cents"])
        result = decide(row)
        self.assertEqual(result["baseline"]["cents_per_accepted"], 500)
        self.assertEqual(result["ai"]["total_cents"], 572000)
        self.assertEqual(result["ai"]["cents_per_accepted"], 650)
        self.assertEqual(
            result["reasons"], ["fewer accepted outcomes", "higher cost per acceptance"]
        )

    def test_missing_is_not_zero(self):
        for arm in ("baseline", "ai"):
            for key in self.row[arm]:
                row = deepcopy(self.row)
                del row[arm][key]
                with self.subTest(arm=arm, key=key):
                    self.assertEqual(decide(row)["decision"], "REVIEW")
        self.assertIsNone(decide(PILOTS[2])["ai"]["total_cents"])

    def test_safety_overrides_partial_evidence(self):
        del self.row["baseline"]
        self.row["ai"]["incidents"] = 1
        result = decide(self.row)
        self.assertEqual(result["decision"], "STOP")
        self.assertIn("ai safety incident", result["reasons"])

    def test_owner_gate(self):
        del self.row["approved"]
        self.assertEqual(decide(self.row)["decision"], "REVIEW")
        self.row["approved"] = False
        self.assertEqual(decide(self.row)["decision"], "STOP")

    def test_zero_denominators(self):
        self.row["baseline"]["accepted"] = 0
        self.assertEqual(decide(self.row)["decision"], "REVIEW")
        self.row["ai"]["accepted"] = 0
        self.assertEqual(decide(self.row)["decision"], "STOP")
        self.assertIsNone(decide(self.row)["ai"]["cents_per_accepted"])
        self.row.update(eligible=0, used=0)
        self.assertEqual(decide(self.row)["decision"], "REVIEW")

    def test_no_exposure_or_no_gain(self):
        self.assertEqual(decide(dict(self.row, used=0))["decision"], "REVIEW")
        self.row["ai"] = self.row["baseline"].copy()
        self.assertEqual(decide(self.row)["decision"], "REVIEW")
        self.row["ai"]["review_cents"] += 1
        self.assertEqual(decide(self.row)["decision"], "STOP")

    def test_invalid_measurements(self):
        for field, value in (
            ("unit", ""),
            ("version", "v2"),
            ("approved", 1),
            ("used", 1001),
            ("eligible", -1),
            ("ai", []),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                decide(dict(self.row, **{field: value}))
        for field, value in (
            ("accepted", 1001),
            ("incidents", False),
            ("direct_cents", -1),
            ("rework_cents", 0.1),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                decide(dict(self.row, ai=dict(self.row["ai"], **{field: value})))


if __name__ == "__main__":
    unittest.main()
