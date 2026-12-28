"""Independent expectations for the two synthetic review decisions."""

import unittest
from dataclasses import replace
from hashlib import sha256

import release_policy as g
import replay


class Review(unittest.TestCase):
    def test_patch(self):
        for code, tests, green, at_limit in [
            (replay.CURRENT, replay.TEST, False, False),
            (replay.FIX_CODE, replay.TEST, True, True),
            (replay.CURRENT, replay.FIX_TEST, True, False),
        ]:
            passed, values = replay.run(code, tests)
            self.assertEqual(passed, green)
            self.assertEqual(values, ("True", str(at_limit), "False"))
            self.assertEqual(replay.review(values, None), "REVIEW")
            for policy, accepts in [("up to 100", True), ("under 100", False)]:
                self.assertEqual(
                    replay.review(values, policy),
                    "MATCH" if accepts == at_limit else "MISMATCH",
                )

    def test_recheck(self):
        team = g.organization(200)[0]
        task = g.submit(team, "v2")
        build = b"sample build"
        digest = sha256(build).hexdigest()
        approval = g.Approval(task, digest, team.actors[1], 5, "p1", team.regulated)
        waiver = g.Waiver(task, team.actors[2], 3, digest, "p1", team.regulated)
        policy = g.Policy(team, 1, approval, "p1", waiver)

        def check(now, smoke=False, artifact=build):
            controls = {"protected-ci", "privacy"}
            if smoke:
                controls.add("team-smoke")
            return g.decide(
                task, task.repo, artifact, controls, replace(policy, now=now)
            )

        self.assertEqual(check(2), "ALLOW")
        self.assertEqual(check(3), "HOLD")
        self.assertEqual(check(3, True), "ALLOW")
        self.assertEqual(check(5, True), "HOLD")
        self.assertEqual(check(2, True, b"other build"), "HOLD")

    def test_decision_counts(self):
        rows = g.compare()
        self.assertEqual(len(rows), 37)
        self.assertEqual(sum(r["static"] == "ALLOW" for r in rows), 30)
        self.assertEqual(sum(r["rechecked"] == "ALLOW" for r in rows), 22)
        self.assertEqual(
            sum(r["static"] == "ALLOW" and r["rechecked"] == "HOLD" for r in rows), 8
        )
