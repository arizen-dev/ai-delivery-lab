"""Run with the same pytest environment as benchmarks/review.py."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def test_review(tmp_path):
    # An output directory inside a checkout inherits pytest's root discovery.
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "checkout"\n')
    out = tmp_path / "private run"
    cmd = [sys.executable, "-B", str(Path(__file__).with_name("review.py")), str(out)]
    subprocess.run(cmd, check=True, timeout=120)
    assert out.stat().st_mode & 0o777 == 0o700
    summary = json.loads((out / "summary.json").read_text())
    assert summary["hidden_failures"] == summary["escapes"] == 1

    def digest(name):
        return hashlib.sha256((out / name).read_bytes()).hexdigest()

    assert digest("baseline.zip") != digest("build.zip")
    assert digest("rollback.patch") != digest("change.patch")
    names = {}
    for run, failed in [
        ("baseline", 0),
        ("retry-baseline", 0),
        ("first", 1),
        ("retry", 0),
        ("selected", 0),
        ("full", 1),
        ("restored", 0),
    ]:
        tree = ET.parse(out / f"{run}.xml")
        names[run] = {
            (t.get("classname"), t.get("name")) for t in tree.iter("testcase")
        }
        assert len(tree.findall(".//failure")) == failed
        if "baseline" not in run:
            assert json.loads((out / f"{run}.json").read_text()) == {
                "patch_sha256": digest(
                    "rollback.patch" if run == "restored" else "change.patch"
                ),
                "artifact_sha256": digest(
                    "baseline.zip" if run == "restored" else "build.zip"
                ),
                "junit_sha256": digest(f"{run}.xml"),
            }
    assert names["first"] == names["retry"] == names["retry-baseline"]
    assert names["selected"] < names["full"] == names["baseline"]
    assert names["restored"] == names["baseline"]
    assert (out / "restored.log").read_text().splitlines()[-1].startswith("PASS |")
    assert summary["tests_saved"] == len(names["full"] - names["selected"])
    prior = digest("summary.json")
    assert subprocess.run(cmd, check=False, timeout=10).returncode == 2
    assert digest("summary.json") == prior
