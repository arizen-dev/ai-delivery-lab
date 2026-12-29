"""Review a real local patch against controlled per-attempt JUnit observations."""

import hashlib
import json
import shutil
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

    def review(
        self, expected, *extras, attempts=1, ceiling=5, file_error=False, prefix=()
    ):
        report, binding = self.args
        run = subprocess.run(
            [
                *prefix,
                sys.executable,
                "-IB" if sys.flags.isolated else "-ESB",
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
        if file_error:
            self.assertIn("Choose a new writable path", run.stderr)
        else:
            self.assertFalse(run.stderr)
        self.assertNotIn("nonpublic-input", run.stdout)
        self.assertNotIn(str(self.root), run.stdout)
        title = "Rehearsal" if "--inject" in extras else "Pull request evidence"
        self.assertIn("## " + title, run.stdout)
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

    def test_injection_retains_inventory_and_leaves_evidence_unchanged(self):
        first = self.run_files("first", "1", "<failure>nonpublic-input</failure>")
        prior = ("--earlier", *first, "--max-retries", "1", "--format", "github")
        evidence = {
            p: p.read_bytes() for p in (*first, *self.args, self.patch, self.artifact)
        }
        for fault, reason in (
            ("drop-first", "1 of 2 declared reports"),
            ("copy-latest", "same report cannot establish two attempts"),
        ):
            out = self.review(2, *prior, "--inject", fault, attempts=2)
            self.assertIn(f"Rehearsal · {fault} · INCONCLUSIVE", out)
            self.assertIn(reason, out)
            self.assertIn("Repeat without --inject", out)
        self.assertEqual(evidence, {p: p.read_bytes() for p in evidence})
        self.assertIn("| 1 | HOLD |", self.review(1, *prior, attempts=2))

    @unittest.skipUnless(shutil.which("prlimit"), "requires prlimit")
    def test_interrupted_save_leaves_no_pass_fragment(self):
        page = self.root / "report.html"
        before = set(self.root.iterdir())
        output = self.review(
            2,
            "--html",
            page,
            prefix=("prlimit", "--fsize=512", "--"),
            file_error=True,
        )
        self.assertIn("Pull request evidence · PASS", output)
        self.assertEqual(before, set(self.root.iterdir()))
        self.review(0, "--html", page)
        self.assertTrue(page.read_bytes().rstrip().endswith(b"</html>"))

    def test_html_is_private_and_never_replaces_files(self):
        first = self.run_files("first", "1", "<failure>nonpublic-input</failure>")
        prior = ("--earlier", *first, "--max-retries", "1")
        page = self.root / "report.html"
        self.review(1, *prior, "--html", page, attempts=2)
        original = page.read_bytes()
        self.assertEqual(0, page.stat().st_mode & 0o077)
        text = original.decode()
        self.assertIn("Report 1 · HOLD", text)
        self.assertIn("Report 2 · PASS", text)
        self.assertIn("previously passing 1", text)
        self.assertIn("default-src 'none'", text)
        self.assertNotIn("<script", text)
        self.assertNotIn("nonpublic-input", text)
        self.assertNotIn(str(self.root), text)
        self.review(2, "--html", page, file_error=True)
        self.review(1, *prior, "--html", page, attempts=2, file_error=True)
        self.assertEqual(original, page.read_bytes())
