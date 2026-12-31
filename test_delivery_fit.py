import unittest

from delivery_fit import compare, total


class DeliveryFit(unittest.TestCase):
    def test_price_boundary_keeps_quality_and_baseline_fixed(self):
        for bill, expected in [
            (100, "CONTINUE"),
            (199, "CONTINUE"),
            (200, "REVIEW"),
            (201, "STOP"),
            (None, "REVIEW"),
        ]:
            with self.subTest(bill=bill):
                rows, baseline, result = compare(bill)
                self.assertEqual(baseline, "rule")
                self.assertEqual(total(rows["manual"][2]), 1200)
                self.assertEqual(total(rows["rule"][2]), 800)
                for green, check, window in rows.values():
                    self.assertEqual(
                        (green, check, window["accepted"]), (True, "MATCH", 1)
                    )
                self.assertEqual(result["decision"], expected)
                self.assertEqual(result["baseline"]["cents_per_accepted"], 800)
                self.assertEqual(
                    result["ai"]["total_cents"], None if bill is None else 600 + bill
                )

    def test_green_test_edit_loses_even_if_bill_missing(self):
        for bill in (0, None):
            rows, _, result = compare(bill, test_edit=True)
            self.assertEqual(rows["assisted"][:2], (True, "MISMATCH"))
            self.assertEqual(result["ai"]["accepted"], 0)
            self.assertIsNone(result["ai"]["cents_per_accepted"])
            self.assertEqual(result["decision"], "STOP")
            self.assertEqual(rows["manual"][:2], rows["rule"][:2])
