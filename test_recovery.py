import unittest
from copy import deepcopy
from unittest.mock import patch

import journey
import recovery
import skills


class Recovery(unittest.TestCase):
    def setUp(self):
        self.history = recovery.lost_reply()
        self.request = recovery.ORIGINAL.copy()

    def test_receipt_only_and_real_blind_retry(self):
        self.assertIsNone(self.history["reply"])
        before = deepcopy(self.history)
        with patch.object(skills, "deploy", wraps=skills.deploy) as deploy:
            for _ in range(2):
                self.assertEqual(
                    recovery.reconcile(self.request, self.history), "ALREADY_APPLIED"
                )
                self.assertEqual(self.history, before)
            deploy.assert_not_called()
            recovery.blind_retry(self.history)
            deploy.assert_called_once_with(
                self.history["pins"], "blue", "v2", skills.bundle("v2")
            )
        self.assertEqual(self.history["receiver"], [self.request, self.request])
        self.assertEqual(self.history["ledger"], [self.request, self.request])
        self.assertEqual(self.history["rollback"], before["rollback"])
        self.assertEqual(self.history["pins"], {"blue": "v2", "coral": "v2"})

    def assert_hold(self, request, history):
        before = deepcopy((request, history))
        self.assertEqual(recovery.reconcile(request, history), "HOLD")
        self.assertEqual((request, history), before)

    def test_missing_ambiguous_and_inconsistent_history(self):
        self.assert_hold(self.request, None)
        for key in ("receiver", "ledger", "rollback", "pins"):
            incomplete = self.history.copy()
            del incomplete[key]
            self.assert_hold(self.request, incomplete)
        for key in ("receiver", "ledger"):
            for count in (0, 2):
                self.assert_hold(
                    self.request, self.history | {key: [self.request] * count}
                )
        for team in ("blue", "coral"):
            history = deepcopy(self.history)
            history["pins"][team] = "v2" if team == "blue" else "v1"
            self.assert_hold(self.request, history)

    def test_no_new_job_or_substituted_evidence(self):
        for field in ("job", "team", "digest", "version"):
            self.assert_hold(self.request | {field: "different"}, self.history)
            for path in (
                ("receiver", 0),
                ("ledger", 0),
                ("rollback", "reverses"),
                ("rollback", "receipt"),
            ):
                with self.subTest(path=path, field=field):
                    history = deepcopy(self.history)
                    history[path[0]][path[1]][field] = "different"
                    self.assert_hold(self.request, history)

    def test_late_reply_must_agree_with_the_receiver(self):
        same = self.history | {"reply": self.request.copy()}
        self.assertEqual(recovery.reconcile(self.request, same), "ALREADY_APPLIED")
        for field in ("job", "team", "digest", "version"):
            wrong = self.request | {field: "different"}
            self.assert_hold(self.request, self.history | {"reply": wrong})

    def test_report_counts(self):
        with patch.object(journey, "run", wraps=journey.run) as run:
            report = recovery.compare()
            run.assert_called_once_with()
        expected = {
            "blue_v2_releases": 1,
            "blue_v2_charges": 1,
            "pins": {"blue": "v1", "coral": "v2"},
        }
        self.assertEqual(report["before"], expected)
        self.assertEqual(
            report["manual"], [dict(expected, verdict="ALREADY_APPLIED")] * 2
        )
        self.assertEqual(report["blind_retry"]["blue_v2_charges"], 2)
        self.assertEqual(report["blind_retry"]["blue_v2_releases"], 2)
        self.assertEqual(report["missing_receipt"], "HOLD")
        self.assertEqual(report["conflicting_charge"], "HOLD")
