import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from hashlib import sha256
from pathlib import Path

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


class KitTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = Path(__file__).resolve().parent
        self.kit = self.root / "approved pair"
        shutil.copytree(self.source / "docs/skills", self.kit)
        self.skill = self.kit / "review-import/SKILL.md"
        self.rule = self.kit / "row-rule.json"
        self.catalog = self.kit / "catalog.json"
        self.lock = self.kit / "team.lock.json"
        self.task = self.kit / "task.json"

    def check(self, code, reason=None):
        def files():
            return {
                p: p.read_bytes()
                for p in self.root.rglob("*")
                if not p.is_symlink() and p.is_file()
            }

        before = files()
        run = subprocess.run(
            [
                sys.executable,
                "-ESB",
                self.source / "skills.py",
                "check",
                "--catalog",
                self.catalog,
                "--lock",
                self.lock,
                "--task",
                self.task,
            ],
            cwd=self.root,
            timeout=5,
            capture_output=True,
            check=False,
        )
        self.assertEqual(files(), before)
        self.assertEqual(run.returncode, code, (run.stdout, run.stderr))
        self.assertEqual(run.stderr, b"")
        self.assertEqual(len(run.stdout.splitlines()), 1)
        self.assertNotIn(b"publish", run.stdout)
        self.assertNotIn(bytes(self.root), run.stdout)
        self.assertNotIn(b"approved pair", run.stdout)
        receipt = json.loads(run.stdout)
        self.assertEqual(receipt["verdict"], ("PASS", "HOLD", "INCONCLUSIVE")[code])
        self.assertEqual(receipt["tools"], [])
        if reason:
            self.assertIn(reason, receipt["reason"])
        return receipt

    def change(self, file, **values):
        file.write_text(json.dumps({**json.loads(file.read_bytes()), **values}) + "\n")

    def test_exact_bytes_and_no_grant(self):
        receipt = self.check(0)
        self.assertEqual(receipt["team"], "blue")
        self.assertEqual(
            (receipt["context_bytes"], receipt["max_context_bytes"]), (392, 392)
        )
        parts = [p.read_bytes() for p in (self.skill, self.rule, self.task)]
        self.assertEqual(list(map(len, parts)), [239, 76, 75])
        self.assertEqual(
            receipt["context_sha256"], sha256(b"\n".join(parts)).hexdigest()
        )
        for field, file in (
            ("catalog", self.catalog),
            ("lock", self.lock),
            ("skill", self.skill),
            ("knowledge", self.rule),
            ("task", self.task),
        ):
            self.assertEqual(
                receipt[field + "_sha256"], sha256(file.read_bytes()).hexdigest()
            )

    def test_no_truncation_or_same_size_substitution(self):
        self.change(self.lock, max_context_bytes=391)
        held = self.check(1, "ceiling")
        self.assertEqual((held["context_bytes"], held["max_context_bytes"]), (392, 391))
        self.change(self.lock, max_context_bytes=392)
        self.skill.write_bytes(self.skill.read_bytes().replace(b"Never", b"never"))
        self.assertEqual(self.skill.stat().st_size, 239)
        self.check(1, "skill digest")

    def test_individually_approved_but_incompatible(self):
        self.rule.write_bytes(
            self.rule.read_bytes().replace(b'"schema":2', b'"schema":3')
        )
        knowledge = json.loads(self.catalog.read_bytes())["knowledge"]
        knowledge.update(
            version="4.0.0", sha256=sha256(self.rule.read_bytes()).hexdigest()
        )
        self.change(self.catalog, knowledge=knowledge)
        self.change(self.lock, knowledge="row-limit@4.0.0")
        self.check(1, "incompatible knowledge schema")
        # A reviewed compatible procedure changes the decision with the same snapshot.
        skill = json.loads(self.catalog.read_bytes())["skill"]
        skill.update(version="2.2.0", accepts_kb_schema=[3])
        self.change(self.catalog, skill=skill)
        self.change(self.lock, skill="review-import@2.2.0")
        self.check(0)

    def test_missing_proof_and_bad_task_are_never_a_grant(self):
        raw = self.task.read_bytes()
        for value in (
            raw[:-2] + b',"tools":["publish"]}',
            raw[:-2] + b',"data_rows":100}',
            raw.replace(b"100", b"true"),
            raw.replace(b"100", b"1.0"),
            b"\xff",
        ):
            with self.subTest(value=value):
                self.task.write_bytes(value)
                self.assertIsNone(self.check(2)["context_bytes"])
        self.task.unlink()
        self.assertIsNone(self.check(2)["task_sha256"])

    def test_exact_selectors_and_types(self):
        original = self.lock.read_bytes()
        for change, code in (
            ({"team": "elsewhere"}, 1),
            ({"release": "r6"}, 1),
            ({"skill": "review-import@latest"}, 1),
            ({"tools": ["write"]}, 1),
            ({"max_context_bytes": 513}, 1),
            ({"max_context_bytes": True}, 2),
            ({"unknown": 0}, 2),
        ):
            with self.subTest(change=change):
                self.lock.write_bytes(original)
                self.change(self.lock, **change)
                self.check(code)
        self.lock.write_bytes(original)
        self.catalog.write_bytes(
            self.catalog.read_bytes().replace(b'"id":', b'"id":"alias","id":', 1)
        )
        self.check(2)

    def test_catalog_files_stay_below_root_without_links(self):
        original = json.loads(self.catalog.read_bytes())["skill"]
        sibling = self.root / "outside.md"
        shutil.copyfile(self.skill, sibling)
        (self.kit / "alias").symlink_to(self.skill.parent, target_is_directory=True)
        (self.kit / "alias.md").symlink_to(sibling)
        for name, code in (
            (str(sibling), 1),
            ("../outside.md", 1),
            ("alias/SKILL.md", 2),
            ("alias.md", 2),
            ("review-import", 2),
            ("absent.md", 2),
        ):
            with self.subTest(file=name):
                self.change(self.catalog, skill={**original, "file": name})
                self.check(code)

    def test_revalidate_one_prior_pair_before_simulated_rollback(self):
        team_locks = {team: self.root / (team + ".json") for team in TEAMS}
        for team, file in team_locks.items():
            shutil.copyfile(self.lock, file)
            self.change(file, team=team)
        before = {team: file.read_bytes() for team, file in team_locks.items()}
        prior = json.loads(self.catalog.read_bytes())["knowledge"]
        self.rule.write_bytes(self.rule.read_bytes().replace(b"100", b"90"))
        prior.update(version="2.9.0", sha256=sha256(self.rule.read_bytes()).hexdigest())
        self.change(self.catalog, release="r6", knowledge=prior)
        self.check(1, "release")
        self.change(self.lock, release="r6", knowledge="row-limit@2.9.0")
        receipt = self.check(0)
        # Only the simulated release owner updates a pin, after eligibility is proven.
        self.assertEqual(receipt["team"], "blue")
        shutil.copyfile(self.lock, team_locks[receipt["team"]])
        self.assertEqual(
            [team for team, p in team_locks.items() if p.read_bytes() != before[team]],
            ["blue"],
        )
        self.assertEqual(
            sha256(team_locks["blue"].read_bytes()).hexdigest(), receipt["lock_sha256"]
        )


if __name__ == "__main__":
    unittest.main()
