"""Run with the same pytest environment as benchmarks/review.py."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def test_review(tmp_path):
    out = tmp_path / "private run"
    cmd = [sys.executable, "-B", str(Path(__file__).with_name("review.py")), str(out)]
    subprocess.run(cmd, check=True, timeout=120)
    assert out.stat().st_mode & 0o777 == 0o700
    summary = json.loads((out / "summary.json").read_text())
    assert summary["hidden_failures"] == summary["escapes"] == 1

    def digest(name):
        return hashlib.sha256((out / name).read_bytes()).hexdigest()

    assert digest("baseline.zip") != digest("build.zip")
    names = {}
    for run, failed in [
        ("baseline", 0),
        ("retry-baseline", 0),
        ("first", 1),
        ("retry", 0),
        ("selected", 0),
        ("full", 1),
    ]:
        tree = ET.parse(out / f"{run}.xml")
        names[run] = {
            (t.get("classname"), t.get("name")) for t in tree.iter("testcase")
        }
        assert len(tree.findall(".//failure")) == failed
        if "baseline" not in run:
            assert json.loads((out / f"{run}.json").read_text()) == {
                "patch_sha256": digest("change.patch"),
                "artifact_sha256": digest("build.zip"),
                "junit_sha256": digest(f"{run}.xml"),
            }
    assert names["first"] == names["retry"] == names["retry-baseline"]
    assert names["selected"] < names["full"] == names["baseline"]
    assert summary["tests_saved"] == len(names["full"] - names["selected"])
    prior = digest("summary.json")
    assert subprocess.run(cmd, timeout=10).returncode == 2
    assert digest("summary.json") == prior
