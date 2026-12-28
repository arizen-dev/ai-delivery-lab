import unittest
from dataclasses import FrozenInstanceError

from skills import APPROVED, TEAMS, USERS, bundle, compare, deploy


class SkillsTest(unittest.TestCase):
    def test_rollout_and_single_team_rollback(self):
        start, upgrade, rollback = compare()
        self.assertEqual(len(USERS), 50)
        self.assertEqual(len(APPROVED["v1"].files), 10)
        self.assertEqual(start[1], start[2])
        for team in USERS.values():
            self.assertEqual(upgrade[1][team], "v2")
            self.assertEqual(upgrade[2][team], "v1" if team == "amber" else "v2")
            self.assertEqual(rollback[1][team], "v1")
            self.assertEqual(
                rollback[2][team], "v1" if team in ("amber", "blue") else "v2"
            )

    def test_rejection_preserves_all_pins(self):
        pins = dict.fromkeys(TEAMS, "v1")
        original = pins.copy()
        changed = bundle("v2")
        changed["skill-10.txt"] += b"!"
        for version, files in [
            ("v2", changed),
            ("v2", bundle("v1")),
            ("v3", bundle("v3")),
            ("v2", {}),
            ("v2", {**bundle("v2"), "extra": b""}),
        ]:
            with self.assertRaises(ValueError):
                deploy(pins, "blue", version, files)
            self.assertEqual(pins, original)

    def test_frozen_approval(self):
        with self.assertRaises(FrozenInstanceError):
            APPROVED["v1"].version = "v3"
        with self.assertRaises(TypeError):
            APPROVED["v3"] = APPROVED["v1"]


if __name__ == "__main__":
    unittest.main()
