"""Synthetic import review. Run with python3 -ESB replay.py. No dependencies."""

import subprocess
import sys
import tempfile
from pathlib import Path

# Outside the proposed patch. Each row says what should happen at 99, 100, 101.
APPROVED = {"up to 100": (True, True, False), "under 100": (True, False, False)}
CURRENT = "def accepts(n):\n    return n < 100\n"
TEST = """import unittest
from importer import accepts

class ImportTest(unittest.TestCase):
    def test_limit(self):
        self.assertTrue(accepts(99))
        self.assertTrue(accepts(100))
        self.assertFalse(accepts(101))
"""
FIX_CODE = CURRENT.replace("< 100", "<= 100")
FIX_TEST = TEST.replace("True(accepts(100))", "False(accepts(100))")
OBSERVE = "from importer import accepts; print(*(accepts(n) for n in (99, 100, 101)))"


def run(code, tests):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "importer.py").write_text(code)
        Path(d, "test_import.py").write_text(tests)

        def python(*args):
            return subprocess.run(
                [sys.executable, "-ESB", *args],
                cwd=d,
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )

        ci = python("-m", "unittest", "-q", "test_import")
        if "Ran 1 test" not in ci.stderr or (
            ci.returncode and "FAILED (failures=1)" not in ci.stderr
        ):
            raise RuntimeError(ci.stderr)
        observed = python("-c", OBSERVE)
        observed.check_returncode()
        return ci.returncode == 0, tuple(observed.stdout.split())


def review(actual, policy):
    if policy not in APPROVED:
        return "REVIEW"
    return "MATCH" if actual == tuple(map(str, APPROVED[policy])) else "MISMATCH"


if __name__ == "__main__":
    for name, code, tests, expected in (
        ("baseline", CURRENT, TEST, (False, "MISMATCH", "MATCH", "REVIEW")),
        ("code change", FIX_CODE, TEST, (True, "MATCH", "MISMATCH", "REVIEW")),
        ("test change", CURRENT, FIX_TEST, (True, "MISMATCH", "MATCH", "REVIEW")),
    ):
        passed, values = run(code, tests)
        result = (passed, *(review(values, policy) for policy in (*APPROVED, None)))
        if result != expected:
            raise RuntimeError((name, result, expected))
        print(
            name,
            "unit test",
            "green" if passed else "red",
            "99/100/101",
            *values,
            "| up to 100, under 100, missing:",
            *result[1:],
        )
