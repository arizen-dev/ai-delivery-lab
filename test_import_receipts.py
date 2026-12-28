import unittest
from hashlib import sha256

from import_receipts import check, execute, lookup, validation_only


class ImportReceipts(unittest.TestCase):
    def test_limit_and_recorded_effect(self):
        rows = []
        data = "pear,2\n" * 100
        self.assertEqual(execute("North", data + "pear,2\n", False, rows), "REJECT")
        self.assertEqual(execute("North", data, None, rows), "REVIEW")
        self.assertEqual(rows, [])
        text = "item,quantity\n" + data
        self.assertEqual(execute("North", text, True, rows), "ACCEPT")
        self.assertEqual(rows, [("North", "7", sha256(text.encode()).hexdigest(), 100)])

    def test_recover_by_team_without_resending(self):
        rows = []
        for team in ("North", "South"):
            execute(team, "item,quantity\n" + "pear,2\n" * 100, True, rows)
        original = rows.copy()
        south = lookup("South", rows)
        self.assertEqual(validation_only(2), "CONTINUE")
        self.assertEqual(check("North", None), "REVIEW")
        self.assertEqual(check("North", south), "HOLD")
        self.assertEqual(check("South", south), "CONFIRMED")
        for _ in range(2):
            self.assertEqual(check("North", lookup("North", rows)), "CONFIRMED")
            self.assertEqual(rows, original)

    def test_conflicting_capture(self):
        text = "item,quantity\n" + "pear,2\n" * 100
        receipt = ("North", "7", sha256(text.encode()).hexdigest(), 100)
        for evidence in ([], [receipt, receipt], [("North", "8", *receipt[2:])],
                         [(*receipt[:2], "other", 100)], [(*receipt[:3], 99)]):
            with self.subTest(evidence=evidence):
                self.assertEqual(check("North", evidence), "HOLD")
