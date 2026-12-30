"""Run from a trusted checkout: python -B benchmarks/review.py NEW_DIRECTORY.

Requires Git and pytest. Only disposable copies are changed. "Full" means both
CLI test files below. The failed attempt tests installation, not application
behavior. Keep the output private because pytest XML can contain local paths.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from time import perf_counter_ns
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
FULL = ("test_change.py", "test_inputs.py")
SELECTED = FULL[:1]
RETRY = ("test_inputs.py::DeliveryInputs::test_git_merge_trailers",)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def results(path):
    cases = {}
    for case in ET.parse(path).iter("testcase"):
        key = case.attrib["classname"] + "::" + case.attrib["name"]
        if (
            key in cases
            or case.find("skipped") is not None
            or case.find("error") is not None
        ):
            raise ValueError(f"{path.name}: ambiguous, skipped or errored test")
        cases[key] = case.find("failure") is None
    if not cases:
        raise ValueError(f"{path.name}: no named tests")
    return cases


def run(out, *, monorepo=False):
    out = out.resolve()
    out.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(dir=out) as folder:
        work = Path(folder)
        env = {
            "PATH": os.defpath,
            "HOME": folder,
            "TMPDIR": folder,
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
        }

        def command(cwd, *args, expected=0):
            p = subprocess.run(
                args, check=False, cwd=cwd, env=env, capture_output=True, timeout=90
            )
            if p.returncode != expected:
                raise RuntimeError(
                    (p.stdout + p.stderr).decode(errors="replace")[-2000:]
                )
            return p.stdout

        # Use a private index so this also works from an exported source tree.
        source = work / "source"
        service = source / "services/review" if monorepo else source
        package = service / "src/ai_delivery"
        package.mkdir(parents=True)
        for path in (ROOT / "src/ai_delivery").glob("*.py"):
            shutil.copyfile(path, package / path.name)
        for test in FULL:
            shutil.copyfile(ROOT / test, source / test)
        if monorepo:
            # Git sees both services. The ZIP still contains just the reviewed one.
            shutil.copytree(package, source / "services/worker/src/ai_delivery")
        tracked = "services" if monorepo else "src"
        command(source, "git", "init", "-q")
        command(source, "git", "add", tracked)
        patch = out / "change.patch"
        build = out / "baseline.zip"
        runs = {}
        windows = {}

        def suite(name, tests, *, missing=False, fails=False, baseline=None):
            # Each attempt gets its own unpacked tree, with identical archived bytes.
            case = work / name
            with ZipFile(build) as archive:
                archive.extractall(case)
            for test in FULL:
                shutil.copyfile(source / test, case / test)
            if missing:
                # The CLI subprocess imports from src. Leave the package unpacked
                # but outside that search path for this attempt only.
                (case / "src/ai_delivery").rename(case / "unmounted")
            xml = out / f"{name}.xml"
            started = perf_counter_ns()
            command(
                case,
                sys.executable,
                "-B",
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                # Keep test IDs relative to the unpacked build even inside a checkout.
                "--rootdir=.",
                "--junitxml",
                xml,
                *tests,
                expected=int(fails),
            )
            windows[name] = (started, perf_counter_ns())
            cases = results(xml)
            failed = sorted(key for key, passed in cases.items() if not passed)
            if bool(failed) != fails or (
                missing and b"No module named 'ai_delivery'" not in xml.read_bytes()
            ):
                raise ValueError(f"{name}: unexpected failure evidence")
            runs[name] = {"tests": len(cases), "failures": failed}
            if baseline:
                binding = out / f"{name}.json"
                save(
                    binding,
                    {
                        "patch_sha256": digest(patch),
                        "junit_sha256": digest(xml),
                        "artifact_sha256": digest(build),
                    },
                )
                log = command(
                    ROOT / "src",
                    sys.executable,
                    "-ESB",
                    "-m",
                    "ai_delivery.cli",
                    "check-change",
                    patch,
                    xml,
                    "--baseline",
                    out / baseline,
                    "--binding",
                    binding,
                    "--artifact",
                    build,
                    expected=int(fails or name == "selected"),
                )
                (out / f"{name}.log").write_bytes(log)
            return cases

        def pack():
            with ZipFile(build, "w") as archive:
                for path in sorted(package.glob("*.py")):
                    archive.writestr(
                        ZipInfo(path.relative_to(service).as_posix()), path.read_bytes()
                    )

        pack()
        before = suite("baseline", FULL)
        control = suite("retry-baseline", RETRY)
        # One shared parser regression. Treating a local clock as UTC changes
        # elapsed hours for a PR whose two timestamps have different offsets.
        dep = package / "inputs.py"
        old = b"datetime.fromisoformat(value).astimezone(UTC)"
        original = dep.read_bytes()
        if original.count(old) != 1:
            raise ValueError("timestamp parser changed; review the mutation")
        dep.write_bytes(
            original.replace(
                old, old.replace(b"astimezone(UTC)", b"replace(tzinfo=UTC)")
            )
        )
        patch.write_bytes(
            command(source, "git", "diff", "--no-ext-diff", "--no-textconv")
        )
        build = out / "build.zip"
        pack()
        first = suite(
            "first", RETRY, missing=True, fails=True, baseline="retry-baseline.xml"
        )
        retry = suite("retry", RETRY, baseline="retry-baseline.xml")
        selected = suite("selected", SELECTED, baseline="baseline.xml")
        full = suite("full", FULL, fails=True, baseline="baseline.xml")
        if first.keys() != control.keys() or retry != control:
            raise ValueError("retry changed the suite")
        if full.keys() != before.keys() or not selected.items() < full.items():
            raise ValueError(
                "selection and full suite disagree on coverage or outcomes"
            )
        escapes = sorted(key for key in full.keys() - selected.keys() if not full[key])
        if escapes != [
            "test_inputs.DeliveryInputs::test_equal_ceiling_counts_pr_once_even_after_rework"
        ]:
            raise ValueError("expected only the offset-sensitive PR regression")
        # A reversal has a different patch and needs its own report on the
        # restored artifact. Leave every failing observation intact.
        command(source, "git", "add", tracked)
        dep.write_bytes(original)
        patch = out / "rollback.patch"
        patch.write_bytes(
            command(source, "git", "diff", "--no-ext-diff", "--no-textconv")
        )
        build = out / "baseline.zip"
        restored = suite("restored", FULL, baseline="baseline.xml")
        if restored != before:
            raise ValueError("the restored artifact did not recover the original suite")
        summary = {
            "runs": runs,
            "tests_saved": len(full) - len(selected),
            "escapes": len(escapes),
            "missed": escapes,
            "hidden_failures": len(runs["first"]["failures"]),
        }
        save(out / "summary.json", summary)
        # Bound the entire retry interval, including time between processes.
        # Both exercises use local CPU and zero paid provider calls.
        for base, attempts, diff, archive in (
            ("retry-baseline", ["first", "retry"], "change.patch", "build.zip"),
            ("baseline", ["restored"], "rollback.patch", "baseline.zip"),
        ):
            save(
                out / f"{attempts[-1]}-metrics.json",
                {
                    "baseline": {
                        "junit_sha256": digest(out / f"{base}.xml"),
                        "latency_ns": windows[base][1] - windows[base][0],
                        "cost_cents": 0,
                    },
                    "current": {
                        "patch_sha256": digest(out / diff),
                        "artifact_sha256": digest(out / archive),
                        "junit_sha256": [
                            digest(out / f"{name}.xml") for name in attempts
                        ],
                        "latency_ns": windows[attempts[-1]][1]
                        - windows[attempts[0]][0],
                        "cost_cents": 0,
                    },
                },
            )
        print(
            "Retry | first HOLD (package unavailable), retry PASS | same build and selection | hidden failures 1"
        )
        print(
            f"Selection | {len(selected)}/{len(full)} tests | saved {summary['tests_saved']} | escapes {len(escapes)}"
        )
        print("Selected | pytest green, required suite HOLD")
        print("Full | HOLD |", *escapes)
        print(f"Restored | PASS | {len(restored)}/{len(before)} required tests")
        return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="new private directory with an existing parent"
    )
    parser.add_argument(
        "--monorepo",
        action="store_true",
        help="nest the reviewed package under services/review beside an unchanged worker",
    )
    args = parser.parse_args()
    try:
        run(args.output, monorepo=args.monorepo)
    except FileExistsError:
        parser.error("choose a new output directory")
