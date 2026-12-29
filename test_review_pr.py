"""Review a real local patch against controlled per-attempt JUnit observations."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.patch = self.root / "review.patch"
        self.artifact = self.root / "file"
        self.artifact.write_text("nonpublic-input\n")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "--", "file"], cwd=self.root, check=True)
        self.artifact.write_text("nonpublic-input\nnew content\n")
        self.patch.write_bytes(
            subprocess.check_output(
                [
                    "git",
                    "diff",
                    "--no-ext-diff",
                    "--no-textconv",
                    "--src-prefix=a/",
                    "--dst-prefix=b/",
                ],
                cwd=self.root,
            )
        )
        self.base, _ = self.run_files("baseline", "1")
        self.args = self.run_files("current", "1.005")

    def run_files(self, name, seconds, failure=""):
        report = self.root / (name + ".xml")
        binding = self.root / (name + ".json")
        time = "" if seconds is None else f' time="{seconds}"'
        report.write_text(
            f'<testsuite><testcase name="nonpublic-input"{time}>{failure}</testcase></testsuite>'
        )
        binding.write_text(
            json.dumps(
                {
                    tag + "_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                    for tag, path in (
                        ("patch", self.patch),
                        ("junit", report),
                        ("artifact", self.artifact),
                    )
                }
            )
        )
        return report, binding

    def review(self, expected, *extras, attempts=1, ceiling=5):
        report, binding = self.args
        run = subprocess.run(
            [
                sys.executable,
                "-ESB",
                "-m",
                "ai_delivery.cli",
                "review-pr",
                self.patch,
                report,
                "--binding",
                binding,
                "--baseline",
                self.base,
                "--artifact",
                self.artifact,
                "--attempts",
                str(attempts),
                "--max-slowdown-ms",
                str(ceiling),
                *extras,
            ],
            cwd=Path(__file__).parent / "src",
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(expected, run.returncode, run.stdout + run.stderr)
        self.assertFalse(run.stderr)
        self.assertNotIn("nonpublic-input", run.stdout)
        self.assertNotIn(str(self.root), run.stdout)
        self.assertIn("## Pull request evidence", run.stdout)
        self.assertIn("distinct attempt in the protected CI history", run.stdout)
        self.assertIn("no merge or deployment authority", run.stdout)
        return run.stdout

    def test_exact_allowance_and_one_nanosecond_over(self):
        self.review(0)
        self.args = self.run_files("current", "1.005000001")
        self.assertIn("duration budget exceeded", self.review(1))

    def test_missing_and_copied_observations(self):
        self.assertIn("CI inventory", self.review(2, "--max-retries", "1", attempts=2))
        self.assertIn(
            "same report",
            self.review(2, "--earlier", *self.args, "--max-retries", "1", attempts=2),
        )
        self.args = self.run_files("current", None)
        self.assertIn("durations", self.review(2))

    def test_previous_failure_survives_green_retry(self):
        first = self.run_files("first", "1", "<failure>nonpublic-input</failure>")
        out = self.review(1, "--earlier", *first, "--max-retries", "1", attempts=2)
        self.assertIn("**Report 1** HOLD", out)
        self.assertIn("**Report 2** PASS", out)
        self.assertIn("Pause the merge", out)

    def test_policy_veto_wins_with_incomplete_inventory(self):
        self.assertIn("retry count", self.review(1, attempts=2))
        self.assertIn("protected file", self.review(1, "--protect", "file"))
