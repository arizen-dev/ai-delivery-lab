import unittest

from intake import count_records, decision


class Imports(unittest.TestCase):
    def test_equal_line_counts_opposite_decisions(self):
        data = "pear,2\n" * 100
        for text, header, want in (
            ("item,quantity\n" + data, True, "ACCEPT"),
            ("pear,2\n" + data, False, "REJECT"),
            (data, False, "ACCEPT"),
            ("item,quantity\n" + data + "pear,2\n", True, "REJECT"),
        ):
            with self.subTest(header=header, lines=len(text.splitlines())):
                self.assertEqual(decision(count_records(text, header)), want)

    def test_schema_and_embedded_newline(self):
        self.assertEqual(count_records('"red\npear",1\n', False), 1)
        for text, flag in [
            ("pear,2\n", True),
            ("pear,2\n", None),
            ("item,quantity\n", False),
            ('"open,2', False),
        ]:
            self.assertEqual(decision(count_records(text, flag)), "REVIEW")
