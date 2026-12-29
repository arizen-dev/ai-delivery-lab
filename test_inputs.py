"""Focused CLI checks using temporary, caller-owned exports."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"


class DeliveryInputs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, expected, *args):
        p = subprocess.run(
            [
                sys.executable,
                "-IB" if sys.flags.isolated else "-ESB",
                "-m",
                "ai_delivery.cli",
                *args,
            ],
            cwd=SRC,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        self.assertNotIn("private-login", p.stdout + p.stderr)
        return p.stdout

    def save(self, data, name="input.json"):
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return str(path)

    def entries(self):
        review = {"author": {"login": "private-login"}, "state": "APPROVED"}
        first = {
            "number": 7,
            "createdAt": "2026-03-01T10:00:00Z",
            "mergedAt": "2026-03-01T15:00:00+01:00",
            "labels": [{"name": "baseline"}],
            "reviews": [review],
        }
        second = dict(
            first,
            number=12,
            labels=[{"name": "ai-assisted"}],
            mergedAt="2026-03-01T12:00:00Z",
            reviews=[dict(review, state="CHANGES_REQUESTED"), review],
        )
        return [first, second]

    def test_equal_ceiling_counts_pr_once_even_after_rework(self):
        text = self.cli(
            0, "audit-prs", self.save(self.entries()), "--reviewer-ceiling", "2"
        )
        self.assertIn("busiest reviewer 2/2", text)
        self.assertIn("baseline | PRs 1 | median cycle 4.00 h", text)
        self.assertIn(
            "ai-assisted | PRs 1 | median cycle 2.00 h (n=1) | rework 1/1", text
        )

    def test_git_merge_trailers(self):
        path = self.root / "merges.tsv"
        path.write_text(
            "".join(
                f"{k}\t2026-03-01T12:00:00Z\tPR-Opened-At: 2026-03-01T10:00:00Z\t"
                f"Reviewed-by: private-login\tAI-Assisted: {flag}\tRework: no\n"
                for k, flag in (("9bc", "no"), ("7fb", "yes"))
            )
        )
        self.assertIn(
            "PASS",
            self.cli(
                0, "audit-prs", str(path), "--format", "git", "--reviewer-ceiling", "3"
            ),
        )

    def test_missing_assignment_is_not_a_baseline(self):
        rows = self.entries()
        rows[1]["labels"] = []
        text = self.cli(2, "audit-prs", self.save(rows), "--reviewer-ceiling", "2")
        self.assertIn("unclassified 1", text)

    def test_overload_overrides_missing_date(self):
        rows = self.entries()
        del rows[0]["createdAt"]
        text = self.cli(1, "audit-prs", self.save(rows), "--reviewer-ceiling", "1")
        self.assertIn("over ceiling 1/1", text)
        self.assertIn("HOLD", text)

    def teams(self):
        # One shared ten-skill release for five teams, each with its own owner.
        pins = {f"skill-{i}": "v3" for i in range(10)}
        rules = {}
        receipts = []
        for i in range(5):
            team, owner = f"team-{i}", f"owner-{i}"
            rules[team] = {"build": "b7", "approvers": [owner], "skills": dict(pins)}
            receipts.append(
                {
                    "team": team,
                    "build": "b7",
                    "skills": dict(pins),
                    "approval": {
                        "by": owner,
                        "at": "2026-03-02T09:00:01Z",
                        "approved": True,
                    },
                    "scan": {"at": "2026-03-02T09:10:00Z", "passed": True},
                }
            )
        return {"max_age_minutes": 60, "teams": rules}, receipts

    def check_release(self, expected, policy, receipts):
        return self.cli(
            expected,
            "check-release",
            self.save(policy, "policy.json"),
            self.save(receipts),
            "--at",
            "2026-03-02T10:00:00Z",
        )

    def test_distinct_teams_can_share_a_bundle(self):
        policy, receipts = self.teams()
        text = self.check_release(0, policy, list(reversed(receipts)))
        self.assertEqual(text.count("PASS | pins"), 5)

    def test_approval_expires_at_exact_limit(self):
        policy, receipts = self.teams()
        receipts[0]["approval"]["at"] = "2026-03-02T11:00:00+02:00"
        text = self.check_release(1, policy, receipts)
        self.assertIn("team-0 | HOLD | approval outside", text)
        self.assertIn("team-1 | PASS", text)

    def test_missing_scan_is_inconclusive(self):
        policy, receipts = self.teams()
        del receipts[3]["scan"]
        self.assertIn("team-3 | INCONCLUSIVE", self.check_release(2, policy, receipts))

    def test_wrong_version_and_borrowed_approval_override_a_gap(self):
        policy, receipts = self.teams()
        receipts[1]["skills"]["skill-7"] = "v4"
        receipts[1]["approval"] = receipts[2]["approval"]
        del receipts[1]["scan"]
        text = self.check_release(1, policy, receipts)
        self.assertIn(
            "team-1 | HOLD | skills mismatch, unapproved reviewer, missing scan", text
        )
        self.assertIn("team-2 | PASS", text)
        self.assertIn("Release | HOLD", text)
