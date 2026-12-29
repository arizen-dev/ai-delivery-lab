"""Exercise the CLI on a patch emitted by Git, never on a hand-written path list."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ChangeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.patch = self.root / "change.diff"
        self.report = self.root / "result.xml"
        self.prior = self.root / "before.xml"
        self.report.write_text(
            '<testsuites><testsuite tests="1" failures="0" errors="0" skipped="0">'
            '<testcase classname="boundary" name="check"/></testsuite></testsuites>'
        )
        self.prior.write_bytes(self.report.read_bytes())
        self.git("init", "-q")
        (self.root / "policy rules").write_text("private-input\n")
        self.git("add", "policy rules")
        self.tree = self.git("write-tree").decode().strip()
        (self.root / "policy rules").write_text("private-input\nnew rule\n")
        self.git("add", "policy rules")
        self.save_patch()

    def git(self, *args):
        return subprocess.check_output(
            ["git", *args],
            cwd=self.root,
            env={
                "PATH": os.defpath,
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
            },
        )

    def save_patch(self):
        self.patch.write_bytes(self.git("diff", "--cached", "--no-ext-diff", self.tree))

    def check(self, code, *args):
        before = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        result = subprocess.run(
            [
                sys.executable,
                "-IB" if sys.flags.isolated else "-ESB",
                "-m",
                "ai_delivery.cli",
                "check-change",
                self.patch,
                self.report,
                *args,
            ],
            cwd=Path(__file__).parent / "src",
            check=False,
            text=True,
            capture_output=True,
        )
        self.assertEqual(code, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            before, {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        )
        self.assertNotIn("private-input", result.stdout + result.stderr)
        self.assertFalse(result.stderr)
        return result.stdout

    def binding(self):
        self.build = self.root / "build.bin"
        self.build.write_bytes(b"private-input\x00build A")
        record = self.root / "ci.json"
        files = {"patch": self.patch, "junit": self.report, "artifact": self.build}
        record.write_text(
            json.dumps(
                {
                    f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                    for key, path in files.items()
                }
            )
        )
        return ("--binding", record, "--artifact", self.build)

    def test_exact_inputs(self):
        args = (*self.binding(), "--baseline", self.prior)
        self.check(0, *args)
        self.build.write_bytes(b"build B")
        self.assertIn("artifact digest mismatch", self.check(1, *args))
        args = (*self.binding(), "--baseline", self.prior)
        self.report.write_bytes(self.report.read_bytes() + b"\n")
        self.assertIn("junit digest mismatch", self.check(1, *args))
        args = (*self.binding(), "--baseline", self.prior)
        self.patch.write_bytes(
            self.patch.read_bytes().replace(b"new rule", b"new term")
        )
        self.assertIn("patch digest mismatch", self.check(1, *args))

    def test_required_suite_independent_of_binding(self):
        args = self.binding()
        self.assertIn("required suite", self.check(2, *args))
        self.assertIn(
            "own required suite", self.check(2, *args, "--baseline", self.report)
        )
        self.build.unlink()
        self.assertIn(
            "approved artifact", self.check(2, *args, "--baseline", self.prior)
        )
        self.report.write_text(self.report.read_text().replace("boundary", "other"))
        args = (*self.binding(), "--baseline", self.prior)
        self.assertIn("no longer passing 1", self.check(1, *args))
        self.build.unlink()
        self.assertIn("no longer passing 1", self.check(1, *args))

    def test_partial_binding(self):
        args = self.binding()
        self.check(2, *args[2:], "--baseline", self.prior)
        record = args[1]
        data = json.loads(record.read_text())
        data["artifact_sha256"] = None
        record.write_text(json.dumps(data))
        self.assertIn(
            "invalid artifact digest", self.check(2, *args, "--baseline", self.prior)
        )
        record.write_text('{"patch_sha256":null,"patch_sha256":null}')
        self.assertIn(
            "cannot read CI binding", self.check(2, *args, "--baseline", self.prior)
        )

    def test_patch_and_same_cases(self):
        out = self.check(0, "--baseline", self.prior)
        self.assertIn("files 1 | +1 -0", out)
        self.assertIn("previously passing 1 | no longer passing 0", out)

    def test_same_total_but_different_green_test(self):
        self.report.write_text(
            self.report.read_text().replace('name="check"', 'name="other"')
        )
        self.assertIn("no longer passing 1", self.check(1, "--baseline", self.prior))

    def test_incomplete_or_unsafe_xml(self):
        self.report.write_text(
            self.report.read_text().replace('tests="1"', 'tests="2"')
        )
        self.assertIn("INCONCLUSIVE", self.check(2))
        self.report.write_text(
            '<!DOCTYPE testsuite><testsuite><testcase name="a"/></testsuite>'
        )
        self.assertIn("cannot read current", self.check(2))
        self.report.write_text('<testsuite failures="1" tests="1"/>')
        self.assertIn("test failure", self.check(1))

    def test_no_prefix_cannot_drop_protected_parent(self):
        (self.root / "src").mkdir()
        (self.root / "src/check").write_text("private-input\n")
        self.git("add", "src/check")
        prior = self.git("write-tree").decode().strip()
        (self.root / "src/check").write_text("changed\n")
        self.patch.write_bytes(self.git("diff", "--no-prefix", prior))
        self.assertIn("cannot read Git patch", self.check(2, "--protect", "src/check"))
        self.patch.write_bytes(
            self.git("diff", "--src-prefix=a/", "--dst-prefix=b/", prior)
        )
        self.assertIn("protected file changed", self.check(1, "--protect", "src/check"))

    def test_observed_veto_survives_other_gap(self):
        (self.root / "policy rules").write_text("private-input\n")
        self.git("mv", "policy rules", "rules")
        self.git("add", "rules")
        self.save_patch()
        self.assertIn(b"rename from policy rules", self.patch.read_bytes())
        self.report.unlink()
        self.assertIn(
            "protected file changed", self.check(1, "--protect", "policy rules")
        )
        self.report.write_text(
            '<testsuite><testcase name="x"><failure>private-input</failure></testcase></testsuite>'
        )
        self.patch.unlink()
        self.assertIn("test failure", self.check(1))
