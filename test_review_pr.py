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
        time = "" if seconds is None else f' time="{seconds}"'
        return self.bind_cases(
            name, f'<testcase name="nonpublic-input"{time}>{failure}</testcase>'
        )

    def bind_cases(self, name, cases):
        report = self.root / (name + ".xml")
        binding = self.root / (name + ".json")
        report.write_text(f"<testsuite>{cases}</testsuite>")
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
        if "pr-comment" in extras or "sarif" in extras:
            data = json.loads(run.stdout)
            if "sarif" in extras:
                self.assertEqual("2.1.0", data["version"])
                (record,) = data["runs"]
                self.assertEqual(expected, record["invocations"][0]["exitCode"])
                rules = {r["id"] for r in record["tool"]["driver"]["rules"]}
                self.assertEqual(rules, {r["ruleId"] for r in record["results"]})
                self.assertEqual(expected == 0, not record["results"])
                summary = record["properties"]
            else:
                summary = data
                self.assertIn("no merge or deployment authority", summary["body"])
            self.assertEqual(expected, summary["exit_code"])
            self.assertEqual(
                ("PASS", "HOLD", "INCONCLUSIVE")[expected], summary["verdict"]
            )
            return data
        title = "Rehearsal" if "--inject" in extras else "Pull request evidence"
        self.assertIn("## " + title, run.stdout)
        self.assertIn("distinct attempt in the protected CI history", run.stdout)
        self.assertIn("no merge or deployment authority", run.stdout)
        return run.stdout

    def test_exact_allowance_and_one_nanosecond_over(self):
        self.review(0)
        self.args = self.run_files("current", "1.005000001")
        self.assertIn("duration budget exceeded", self.review(1))

    def totals(self, *earlier):
        record = json.loads(self.args[1].read_text())
        return {
            "baseline": {
                "junit_sha256": hashlib.sha256(self.base.read_bytes()).hexdigest(),
                "cost_cents": 10,
                "latency_ns": 2000000000,
            },
            "current": {
                **record,
                "junit_sha256": [
                    hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (*earlier, self.args[0])
                ],
                "cost_cents": 12,
                "latency_ns": 2005000000,
            },
        }

    def budget_review(self, code, totals, *extra, fmt="pr-comment", attempts=1):
        file = self.root / "metrics.json"
        file.write_text(json.dumps(totals))
        return self.review(
            code,
            "--format",
            fmt,
            "--metrics",
            file,
            "--max-cost-increase-cents",
            "2",
            "--max-latency-increase-ms",
            "5",
            *extra,
            attempts=attempts,
        )

    def test_ci_comment_reuses_the_unmodified_job_summary(self):
        comment = self.review(0, "--format", "pr-comment")
        self.assertEqual(self.review(0, "--format", "github"), comment["body"])
        self.assertIsNone(comment["metrics"])
        self.assertEqual([], comment["findings"])
        self.assertIsNone(comment["rehearsal"])

    def test_ci_inclusive_boundaries_independent_overruns(self):
        totals = self.totals()
        observed = self.budget_review(0, totals)["metrics"]
        self.assertEqual(2, observed["cost_cents"]["delta"])
        self.assertEqual(5000000, observed["latency_ns"]["delta"])
        for field in ("cost_cents", "latency_ns"):
            totals = self.totals()
            totals["current"][field] += 1
            result = self.budget_review(1, totals, fmt="sarif")["runs"][0]
            self.assertEqual([field], [f["ruleId"] for f in result["results"]])
            self.assertEqual("error", result["results"][0]["level"])

    def test_ci_invalid_values_and_known_failure_precedence(self):
        totals = self.totals()
        for invalid in (False, 1.0, -1, "12", 2**53, None):
            totals["current"]["cost_cents"] = invalid
            result = self.budget_review(2, totals)
            self.assertNotIn("cost_cents", result["metrics"])
        totals["current"]["latency_ns"] += 1
        result = self.budget_review(1, totals, fmt="sarif")["runs"][0]
        self.assertEqual({"error", "warning"}, {f["level"] for f in result["results"]})

    def test_ci_earlier_attempts_bound_in_order_and_charged_together(self):
        first = self.run_files("earlier", "1.001")
        args = ("--earlier", *first, "--max-retries", "1")
        totals = self.totals(first[0])
        self.budget_review(0, totals, *args, attempts=2, fmt="sarif")
        totals["current"]["cost_cents"] += 1
        result = self.budget_review(1, totals, *args, attempts=2)
        self.assertEqual(["PASS", "PASS"], [r["verdict"] for r in result["reports"]])
        self.assertIn("Total cost", result["body"])
        totals["current"]["junit_sha256"].reverse()
        wrong = self.budget_review(1, totals, *args, attempts=2)
        self.assertEqual("metrics-binding", wrong["findings"][0]["rule"])
        self.assertEqual({}, wrong["metrics"])

    def test_ci_metrics_require_exact_inputs(self):
        for side, field in (
            ("current", "patch_sha256"),
            ("current", "artifact_sha256"),
            ("baseline", "junit_sha256"),
        ):
            totals = self.totals()
            totals[side][field] = "0" * 64
            self.assertIn("digest", self.budget_review(1, totals)["body"])
        totals = self.totals()
        totals["current"]["junit_sha256"] = []
        self.budget_review(2, totals)
        totals = self.totals()
        totals["baseline"]["nonpublic-input"] = 0
        self.budget_review(2, totals)

    def test_ci_missing_record_and_bad_json_are_never_free(self):
        self.review(2, "--format", "pr-comment", "--max-cost-increase-cents", "0")
        file = self.root / "missing.json"
        self.review(2, "--format", "sarif", "--metrics", file)
        file.write_text('{"baseline": {}, "baseline": {}}')
        self.review(2, "--format", "pr-comment", "--metrics", file)
        failure = self.review(
            1, "--format", "sarif", "--metrics", file, "--protect", "file"
        )
        self.assertEqual(
            ["error", "warning"], [f["level"] for f in failure["runs"][0]["results"]]
        )

    def test_ci_markdown_and_html_explain_zero_default_and_rehearsal(self):
        file = self.root / "cost.json"
        file.write_text(json.dumps(self.totals()))
        page = self.root / "cost.html"
        out = self.review(1, "--metrics", file, "--html", page)
        for report in (out, page.read_text()):
            self.assertIn("Total cost (USD cents) increased by 2", report)
            self.assertIn("Elapsed time (ns) increased by 5000000", report)
        result = self.review(1, "--format", "pr-comment", "--inject", "corrupt-junit")
        self.assertEqual("corrupt-junit", result["rehearsal"])
        self.assertIn("Rehearsal", result["body"])

    def test_failed_html_updates_text_heading_and_next_step(self):
        opts = ("--html", self.artifact)
        original = self.artifact.read_bytes()
        for fmt in ((), ("--format", "github")):
            for code, extra, verdict, action in (
                (2, (), "INCONCLUSIVE", "Reconcile the missing evidence"),
                (1, ("--protect", "file"), "HOLD", "Investigate the listed failure"),
            ):
                with self.subTest(fmt=fmt, verdict=verdict):
                    body = self.review(code, *opts, *fmt, *extra, file_error=True)
                    self.assertEqual(
                        body.splitlines()[0], f"## Pull request evidence · {verdict}"
                    )
                    self.assertIn("No complete HTML report.", body)
                    self.assertIn("Pause the merge. " + action, body)
                    self.assertEqual(original, self.artifact.read_bytes())

    def test_ci_failed_html_never_exports_a_false_success(self):
        opts = ("--html", self.artifact)
        result = self.review(2, *opts, "--format", "pr-comment", file_error=True)
        self.assertIn("INCONCLUSIVE", result["body"])
        result = self.review(
            1, *opts, "--format", "sarif", "--protect", "file", file_error=True
        )
        self.assertIn(
            "html-output", {r["ruleId"] for r in result["runs"][0]["results"]}
        )
        self.assertEqual("nonpublic-input\nnew content\n", self.artifact.read_text())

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
        self.assertEqual(
            output.splitlines()[0], "## Pull request evidence · INCONCLUSIVE"
        )
        self.assertIn("**Report 1** PASS |", output)
        self.assertEqual(before, set(self.root.iterdir()))
        self.review(0, "--html", page)
        self.assertTrue(page.read_bytes().rstrip().endswith(b"</html>"))

    def test_html_is_private_and_never_replaces_files(self):
        first = self.run_files("first", "1", "<failure>failure-secret</failure>")
        prior = ("--earlier", *first, "--max-retries", "1")
        page = self.root / "report.html"
        self.review(1, *prior, "--html", page, attempts=2)
        original = page.read_bytes()
        self.assertEqual(0, page.stat().st_mode & 0o077)
        text = original.decode()
        self.assertIn("Report 1 · HOLD", text)
        self.assertIn("Report 2 · PASS", text)
        self.assertIn("The last report passed. Report 1 still needs review.", text)
        self.assertIn("Show findings only (1 of 2)", text)
        self.assertIn('href="#report-1"', text)
        self.assertIn("1 failed", text)
        self.assertIn("+5 ms", text)
        self.assertNotIn("failure-secret", text)
        self.assertIn("previously passing 1", text)
        self.assertIn("default-src 'none'", text)
        self.assertNotIn("<script", text)
        self.assertNotIn("nonpublic-input", text)
        self.assertNotIn(str(self.root), text)
        self.review(2, "--html", page, file_error=True)
        self.review(1, *prior, "--html", page, attempts=2, file_error=True)
        self.assertEqual(original, page.read_bytes())

    def test_html_distinguishes_absent_failed_skipped_and_new(self):
        self.base, _ = self.bind_cases(
            "base", "".join(f'<testcase name="{i}" time="1"/>' for i in range(4))
        )
        self.args = self.bind_cases(
            "changes",
            '<testcase name="0" time="1.005000001"/>'
            '<testcase name="1"><skipped/></testcase>'
            '<testcase name="2" time="1"><error/></testcase>'
            '<testcase name="unrelated-new-case" time="9"/>',
        )
        page = self.root / "change.html"
        out = self.review(1, "--html", page)
        self.assertIn("per-test duration budget exceeded", out)
        self.assertIn("missing or invalid required durations", out)
        html = page.read_text()
        self.assertIn("1/4", html)
        self.assertIn("1 absent, 1 failed, 1 skipped", html)
        self.assertIn("comparable 2/4", html)
        self.assertIn("+5.000001 ms", html)
        self.assertNotIn("unrelated-new-case", html)
        self.assertNotIn('id="findings"', html)

    def test_missing_time_keeps_observed_pass_and_omits_delta(self):
        self.args = self.run_files("current", None)
        page = self.root / "missing.html"
        self.assertIn(
            "missing or invalid required durations", self.review(2, "--html", page)
        )
        html = page.read_text()
        self.assertIn("Report 1 · INCONCLUSIVE", html)
        self.assertIn("1/1", html)
        self.assertIn("Unavailable", html)
        self.assertNotIn("nonpublic-input", html)
        self.assertIn("default-src 'none'", html)

    def test_missing_inputs_never_look_like_zero_losses(self):
        self.patch.unlink()
        self.args[0].unlink()
        page = self.root / "gap.html"
        self.review(2, "--html", page)
        text = page.read_text()
        self.assertIn("Patch totals unavailable", text)
        self.assertIn("cannot read current JUnit report", text)
        self.assertNotIn("0/0", text)
        self.assertNotIn("Lost passes </small>None", text)

    def test_inventory_limit_still_blocks_only_passing_rows(self):
        page = self.root / "inventory.html"
        self.review(1, "--html", page, attempts=2)
        text = page.read_text()
        self.assertIn("Report 1 · PASS", text)
        self.assertIn("Pull request evidence · HOLD", text)
        self.assertIn("retry count exceeds the limit", text)
        self.assertNotIn("First HOLD", text)
        self.assertNotIn("Show findings only", text)
