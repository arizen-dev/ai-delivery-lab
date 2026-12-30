"""Small independent controls for the scale run. No clock thresholds on CI hosts."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scale import measure, within_limits


class ScaleTest(unittest.TestCase):
    def test_exact_bounds_and_nonperformance_failures(self):
        same = {
            "errors": 0,
            "traces": 1000,
            "p95_ns": 10_000_000,
            "python_peak_kib": 512,
            "largest_child_kib": 32,
        }
        self.assertTrue(within_limits(same, 1000, 10, 544))
        for name, value in (
            ("p95_ns", 10_000_001),
            ("largest_child_kib", 33),
            ("errors", 1),
            ("traces", 999),
        ):
            self.assertFalse(within_limits({**same, name: value}, 1000, 10, 544))

    def test_one_cycle_and_next_clean_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = measure(Path(tmp), 11)
            raw = (Path(tmp) / "metrics.jsonl").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), result["input_sha256"])
        self.assertEqual(result["errors"], 0, result["first_error"])
        self.assertEqual(result["outcomes"], {"PASS": 3, "HOLD": 4, "INCONCLUSIVE": 4})
        lines = raw.splitlines()
        self.assertEqual(len(lines), 11)
        with self.assertRaises(json.JSONDecodeError):
            json.loads(lines[1])
        self.assertEqual(lines[3].count(b'"baseline":'), 2)
        with self.assertRaises(UnicodeDecodeError):
            lines[4].decode()
        # The independent oracle must retain a known breach beside the missing metric.
        mixed = json.loads(lines[7])
        self.assertNotIn("latency_ns", mixed["current"])
        self.assertEqual(
            mixed["current"]["cost_cents"] - mixed["baseline"]["cost_cents"], 4
        )
        self.assertEqual(json.loads(lines[10])["current"]["cost_cents"], 13)


if __name__ == "__main__":
    unittest.main()
