"""Run with the same pytest environment as benchmarks/review.py."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from pytest import fixture


@fixture(scope="module")
def reports(tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("checkout")
    # An output directory inside a checkout inherits pytest's root discovery.
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "checkout"\n')
    out = tmp_path / "private run"
    cmd = [
        sys.executable,
        "-B",
        str(Path(__file__).with_name("review.py")),
        str(out),
        "--monorepo",
    ]
    subprocess.run(cmd, check=True, timeout=120)
    return out


def test_review(reports):
    out = reports
    assert out.stat().st_mode & 0o777 == 0o700
    for patch in ("change.patch", "rollback.patch"):
        stats = subprocess.check_output(
            ["git", "apply", "--numstat", "-z"],
            input=(out / patch).read_bytes(),
            cwd=out,
        )
        assert stats == b"1\t1\tservices/review/src/ai_delivery/inputs.py\x00"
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
    for base, ordered, diff, archive in (
        ("retry-baseline", ["first", "retry"], "change.patch", "build.zip"),
        ("baseline", ["restored"], "rollback.patch", "baseline.zip"),
    ):
        data = json.loads((out / f"{ordered[-1]}-metrics.json").read_text())
        assert data["baseline"]["junit_sha256"] == digest(f"{base}.xml")
        current = data["current"]
        assert current["junit_sha256"] == [digest(f"{name}.xml") for name in ordered]
        assert current["patch_sha256"] == digest(diff)
        assert current["artifact_sha256"] == digest(archive)
        for values in data.values():
            assert values["cost_cents"] == 0
            assert type(values["latency_ns"]) is int and values["latency_ns"] > 0
    assert (out / "restored.log").read_text().splitlines()[-1].startswith("PASS |")
    assert summary["tests_saved"] == len(names["full"] - names["selected"])
    prior = digest("summary.json")
    cmd = [
        sys.executable,
        "-B",
        str(Path(__file__).with_name("review.py")),
        str(out),
        "--monorepo",
    ]
    assert subprocess.run(cmd, check=False, timeout=10).returncode == 2
    assert digest("summary.json") == prior


def test_actions_summary(reports):
    # Three views of the producer's actual reports, including its import failure.
    def snapshot():
        return {
            p.name: hashlib.sha256(p.read_bytes()).digest() for p in reports.iterdir()
        }

    before = snapshot()

    def review(last, *options, fmt="github"):
        restored = last == "restored"
        result = subprocess.run(
            [
                sys.executable,
                "-ESB",
                "-m",
                "ai_delivery.cli",
                "review-pr",
                reports / ("rollback.patch" if restored else "change.patch"),
                reports / f"{last}.xml",
                "--format",
                fmt,
                "--binding",
                reports / f"{last}.json",
                "--baseline",
                reports / ("baseline.xml" if restored else "retry-baseline.xml"),
                "--artifact",
                reports / ("baseline.zip" if restored else "build.zip"),
                "--attempts",
                "1" if restored else "2",
                "--max-retries",
                "1",
                "--max-slowdown-ms",
                "1000",
                *options,
            ],
            cwd=Path(__file__).resolve().parents[1] / "src",
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert not result.stderr, result.stderr
        if fmt != "sarif":
            assert "| Report | Result | Reason |" in result.stdout
            assert "no merge or deployment authority" in result.stdout
        assert str(reports) not in result.stdout
        assert "test_git_merge_trailers" not in result.stdout
        assert "No module named" not in result.stdout
        return result

    both = review("retry", "--earlier", reports / "first.xml", reports / "first.json")
    assert both.returncode == 1
    assert both.stdout.startswith("## Pull request evidence · HOLD")
    assert "| 1 | HOLD | test failure or error" in both.stdout
    assert "| 2 | PASS |" in both.stdout

    missing = review("retry")
    assert missing.returncode == 2
    assert missing.stdout.startswith("## Pull request evidence · INCONCLUSIVE")
    assert "1 of 2 declared reports" in missing.stdout

    restored = review("restored")
    assert restored.returncode == 0
    assert restored.stdout.startswith("## Pull request evidence · PASS")
    assert "| 1 | PASS |" in restored.stdout

    metrics = (
        "--metrics",
        reports / "restored-metrics.json",
        "--max-latency-increase-ms",
        "10000",
    )
    sarif = review("restored", *metrics, fmt="sarif")
    assert sarif.returncode == 0
    run = json.loads(sarif.stdout)["runs"][0]
    assert run["results"] == []
    assert run["properties"]["metrics"]["cost_cents"]["delta"] == 0
    retry = review(
        "retry",
        "--earlier",
        reports / "first.xml",
        reports / "first.json",
        "--metrics",
        reports / "retry-metrics.json",
        fmt="pr-comment",
    )
    assert retry.returncode == 1
    record = json.loads(retry.stdout)
    assert record["verdict"] == "HOLD"
    assert record["metrics"]["latency_ns"]["current"] > 0
    assert [r["verdict"] for r in record["reports"]] == ["HOLD", "PASS"]

    damaged = review("restored", "--inject", "corrupt-junit")
    assert damaged.returncode == 1
    assert "Rehearsal · corrupt-junit · HOLD" in damaged.stdout
    assert "cannot read current JUnit report" in damaged.stdout
    assert "junit digest mismatch" in damaged.stdout

    swapped = review(
        "retry",
        "--earlier",
        reports / "first.xml",
        reports / "first.json",
        "--inject",
        "spoof-retry",
    )
    assert swapped.returncode == 1
    assert "Rehearsal · spoof-retry · HOLD" in swapped.stdout
    assert "junit digest mismatch" in swapped.stdout
    assert "the same report cannot establish two attempts" in swapped.stdout

    protected = review(
        "restored", "--protect", "services/review/src/ai_delivery/inputs.py"
    )
    assert protected.returncode == 1
    assert "protected file changed" in protected.stdout
    sibling = review(
        "restored", "--protect", "services/worker/src/ai_delivery/inputs.py"
    )
    assert sibling.returncode == 0
    assert "observed checks passed" in sibling.stdout
    assert snapshot() == before
