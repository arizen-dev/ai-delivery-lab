import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from third_team import compare


def case():
    arm = dict(
        accepted=["01", "x"],
        receipts={"01": 10},
        direct_cents=200,
        review_cents=0,
        rework_cents=0,
        incidents=0,
    )
    ai = dict(arm, receipts={"01": 10}, direct_cents=180)
    return dict(
        team="Amber",
        jobs=["01", "1", "x"],
        required=["01"],
        deadline=10,
        used=3,
        approved=True,
        baseline=arm,
        ai=ai,
    )


class ThirdTeam(unittest.TestCase):
    def cli(self, raw, code=0):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "case.json"
            path.write_text(raw, encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    "-ESB",
                    str(Path(__file__).with_name("third_team.py")),
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=5,
            )
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertFalse(result.stdout)
            self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def test_original_cedar_path_matches_simulation(self):
        root = Path(__file__).parent
        self.assertEqual(
            (root / "cedar.json").read_bytes(),
            (root / "examples/simulations/cedar.json").read_bytes(),
        )

    def test_cedar_guide(self):
        row = json.loads((Path(__file__).parent / "examples/simulations/cedar.json").read_text())
        economics, verdict, _ = compare(row)
        self.assertEqual(verdict, "CONTINUE")
        self.assertEqual(economics["baseline"]["cents_per_accepted"], 1000)
        self.assertEqual(economics["ai"]["cents_per_accepted"], 900)
        row["ai"]["receipts"]["R7"] = 11
        self.assertEqual(compare(row)[1], "STOP")
        del row["ai"]["receipts"]["R7"]
        self.assertEqual(compare(row)[1], "REVIEW")

    def test_cli_same_costs_different_outcomes(self):
        for minute, verdict in [(10, "CONTINUE"), (11, "STOP"), (None, "REVIEW")]:
            row = case()
            row["ai"]["receipts"]["01"] = minute
            output = self.cli(json.dumps(row))
            self.assertIn("economics CONTINUE", output)
            self.assertIn("baseline cents per acceptance 100", output)
            self.assertIn("ai cents per acceptance 90", output)
            self.assertEqual(output.splitlines()[-1].split()[0], verdict)
            if verdict != "CONTINUE":
                self.assertIn('ai job "01"', output)

    def test_last_line_stands_alone_when_economics_pass(self):
        for minute, expected in (
            (6, 'STOP | ai job "01" late at 6 (deadline 5)'),
            (None, 'REVIEW | ai job "01" missing receipt'),
        ):
            row = case()
            row["deadline"] = 5
            row["baseline"]["receipts"]["01"] = 5
            row["ai"]["receipts"]["01"] = minute
            output = self.cli(json.dumps(row))
            self.assertIn("economics CONTINUE", output)
            self.assertEqual(output.splitlines()[-1], expected)

    def test_known_loss_beats_other_missing_proof(self):
        row = case()
        row["required"].append("x")
        row["ai"].update(accepted=["1", "x"], review_cents=None)
        economics, verdict, reasons = compare(row)
        self.assertEqual((economics["decision"], verdict), ("REVIEW", "STOP"))
        self.assertIn('ai job "01" not accepted', reasons)
        row["ai"].update(accepted=["01", "x"], receipts={"x": 11})
        self.assertEqual(compare(row)[1], "STOP")

    def test_baseline_and_ai_cannot_share_proof(self):
        for side in ("baseline", "ai"):
            row = case()
            row[side]["receipts"] = {}
            self.assertEqual(compare(row)[1], "REVIEW")
            row["ai"]["incidents"] = 1
            self.assertEqual(compare(row)[1], "STOP")
        for change in (dict(accepted=["1", "x"]), dict(receipts={"01": 11})):
            row = case()
            row["baseline"].update(change)
            self.assertEqual(compare(row)[1], "REVIEW")

    def test_zero_boundary_and_unknown_cost(self):
        row = case()
        row["deadline"] = 0
        for side in ("ai", "baseline"):
            row[side]["receipts"]["01"] = 0
        self.assertEqual(compare(row)[1], "CONTINUE")
        row["ai"]["rework_cents"] = None
        output = self.cli(json.dumps(row))
        self.assertIn("ai cents per acceptance unknown", output)
        self.assertTrue(output.splitlines()[-1].startswith("REVIEW "))

    def test_bad_values(self):
        for field, value in (
            ("team", " "),
            ("used", 4),
            ("used", None),
            ("approved", 1),
            ("deadline", True),
            ("jobs", ["01", "01"]),
            ("required", []),
            ("required", ["other"]),
            ("accepted", ["other"]),
            ("accepted", ["x", "x"]),
            ("receipts", {"x": 0}),
            ("receipts", {"01": -1}),
            ("receipts", {"01": False}),
            ("direct_cents", 2.0),
            ("incidents", None),
            ("review_cents", -1),
        ):
            row = case()
            (row if field in row else row["ai"])[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                compare(row)

    def test_cli_invalid(self):
        raw = json.dumps(case())
        for bad in (
            "{",
            "[]",
            raw.replace('"01": 10', '"01": 1, "01": 10'),
            raw.replace('"used": 3', '"used": true'),
            raw[:-1] + ', "extra": 0}',
        ):
            self.cli(bad, 2)


if __name__ == "__main__":
    unittest.main()
