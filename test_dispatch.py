import unittest

from dispatch import compare


class Dispatch(unittest.TestCase):
    def test_same_totals_different_team_decisions(self):
        first, changed = compare(46), compare(48)
        self.assertEqual(first["Combined"], changed["Combined"])
        self.assertEqual(first["Priority"]["reasons"], ["fewer accepted outcomes"])
        for team, old, a, b in (
            ("Priority", (48, 48000), (46, 41400), (48, 43200)),
            ("Routine", (40, 40000), (46, 41400), (44, 39600)),
            ("Combined", (88, 88000), (92, 82800), (92, 82800)),
        ):
            for trial, expected in ((first, a), (changed, b)):
                with self.subTest(team=team, accepted=expected[0]):
                    row = trial[team]
                    for arm, pair in (("baseline", old), ("ai", expected)):
                        stats = row[arm]
                        self.assertEqual((stats["accepted"], stats["total_cents"]), pair)
                    stop = team == "Priority" and trial is first
                    self.assertEqual(row["decision"], "STOP" if stop else "CONTINUE")

    def test_missing_rework_propagates_only_to_affected_windows(self):
        complete = compare(48)
        missing = compare(48, missing_rework=True)
        self.assertEqual(missing["Routine"], complete["Routine"])
        for team in ("Priority", "Combined"):
            row = missing[team]
            self.assertEqual(row["decision"], "REVIEW")
            self.assertEqual(row["reasons"], ["missing ai.rework_cents"])
            self.assertEqual(row["ai"]["accepted"], complete[team]["ai"]["accepted"])
            self.assertIsNone(row["ai"]["total_cents"])
            self.assertIsNone(row["ai"]["cents_per_accepted"])

    def test_allocation_must_fit_both_teams(self):
        for invalid in (41, 51, 46.0):
            with self.assertRaises(ValueError):
                compare(invalid)
