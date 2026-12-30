"""Simulate the three workflow consumers with a saved benchmarks/review.py capture."""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
VERDICTS = ("PASS", "HOLD", "INCONCLUSIVE")


def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def workflow(name):
    source = ROOT / "examples/workflows" / f"{name}.yml"
    data = yaml.load(source.read_text(), Loader=yaml.BaseLoader)
    job = data["jobs"]["review"]
    checkout, download, decision, *after = job["steps"]
    require(list(data["on"]) == ["workflow_call"] and data["permissions"] == {}, name)
    require(job["permissions"] == {"contents": "read"}, name)
    require(
        checkout["with"]
        == {
            "ref": "${{ github.event.pull_request.base.sha || github.sha }}",
            "persist-credentials": "false",
        },
        checkout,
    )
    require(
        download["with"]
        == {
            "name": "delivery-evidence-${{ github.run_attempt }}",
            "path": "${{ runner.temp }}/evidence",
        },
        download,
    )
    for action in [checkout, download, *after]:
        require(re.fullmatch(r"actions/[\w-]+@[0-9a-f]{40}", action["uses"]), action)
    if name == "sarif":
        (upload,) = after
        require("!cancelled()" in upload["if"] and "produced" in upload["if"], upload)
        require(upload["with"]["path"] == "${{ runner.temp }}/review.sarif", upload)
        require(upload["with"]["if-no-files-found"] == "error", upload)
    if name == "pr-comment":
        comment = data["jobs"]["comment"]
        require(
            data["on"]["workflow_call"]["inputs"]["post_comment"]["default"] == "false",
            name,
        )
        require(comment["permissions"] == {"pull-requests": "write"}, name)
        require(
            comment["if"]
            == (
                "${{ !cancelled() && inputs.post_comment && github.event_name == 'pull_request' && "
                "github.event.pull_request.head.repo.full_name == github.repository && "
                "github.run_attempt == '1' && needs.review.outputs.comment != '' }}"
            ),
            comment["if"],
        )
    return data, decision


def stage(capture, directory, case):
    retry = case == "green-retry"
    files = (
        (
            "change.patch",
            "build.zip",
            "retry-baseline.xml",
            "retry-metrics.json",
            "first",
            "retry",
        )
        if retry
        else (
            "rollback.patch",
            "baseline.zip",
            "baseline.xml",
            "restored-metrics.json",
            "restored",
        )
    )
    patch, build, baseline, metrics, *runs = files
    directory.mkdir()
    for name, filename in (
        ("change.patch", patch),
        ("build.zip", build),
        ("baseline.xml", baseline),
    ):
        shutil.copyfile(capture / filename, directory / name)
    for index, stem in enumerate(runs, 1):
        for suffix in (".xml", ".json"):
            shutil.copyfile(
                capture / (stem + suffix), directory / (str(index) + suffix)
            )
    if case != "missing":
        data = json.loads((capture / metrics).read_text())
        # Keep the real patch, build and JUnit bindings. Supply known billing observations.
        data["current"]["cost_cents"] = (
            data["baseline"]["cost_cents"] + 3 + (case == "cost")
        )
        data["current"]["latency_ns"] = (
            data["baseline"]["latency_ns"] + 25000000 + (case == "late")
        )
        (directory / "metrics.json").write_text(json.dumps(data))
    return len(runs)


def simulate(capture, name, workflow_data, case, expected, tmp):
    data, step = workflow_data
    values = {
        "attempts": stage(capture, tmp / "evidence", case),
        "max_slowdown_ms": 10000,
        "max_cost_increase_cents": 3,
        "max_latency_increase_ms": 25,
    }
    summary, output = tmp / "summary", tmp / "output"
    # Allow only the local review tools. No GitHub executable or credentials.
    tools = tmp / "bin"
    tools.mkdir()
    for tool in ("python3.12", "jq", "bash", "ln", "mktemp"):
        (tools / tool).symlink_to(shutil.which(tool))
    env = {
        "PATH": str(tools),
        "RUNNER_TEMP": str(tmp),
        "GITHUB_STEP_SUMMARY": str(summary),
        "GITHUB_OUTPUT": str(output),
    }
    for key, expression in step["env"].items():
        arg = re.fullmatch(r"\$\{\{ inputs\.(\w+) \}\}", expression).group(1)
        env[key] = str(values[arg])
    result = subprocess.run(
        ["/bin/bash", "-eo", "pipefail", "-c", step["run"]],
        env=env,
        cwd=ROOT,
        check=False,
        capture_output=True,
        timeout=15,
    )
    require(result.returncode == expected and not result.stderr, (name, case, result))
    body = summary.read_text()
    require(VERDICTS[expected] in body and str(tmp) not in body, body)
    if name == "sarif":
        require(output.read_text() == "produced=true\n", case)
        doc = json.loads((tmp / "review.sarif").read_text())
        (run,) = doc["runs"]
        require(run["properties"]["exit_code"] == expected, run)
        rules = {f["ruleId"] for f in run["results"]}
        wanted = {
            "cost": "cost_cents",
            "late": "latency_ns",
            "green-retry": "report-check",
            "missing": "metrics-record",
        }
        require(rules == ({wanted[case]} if case in wanted else set()), rules)
    elif name == "pr-comment":
        key, value = output.read_text().strip().split("=", 1)
        require(key == "comment" and len(value.splitlines()) == 1, key)
        (send,) = data["jobs"]["comment"]["steps"]
        # This command can only write the simulated request into the private scratch directory.
        gh = tools / "gh"
        gh.write_text(
            '#!/bin/bash\nprintf "%s\\n" "$*" > "$RUNNER_TEMP/args"\n/bin/cat > "$RUNNER_TEMP/body"\n'
        )
        gh.chmod(0o700)
        env.update(GITHUB_REPOSITORY="example/local", PR="17", PAYLOAD=value)
        subprocess.run(
            ["/bin/bash", "-c", send["run"]], env=env, cwd=tmp, check=True, timeout=5
        )
        require(
            (tmp / "args").read_text().strip()
            == "api --method POST repos/example/local/issues/17/comments --input - --silent",
            case,
        )
        sent = json.loads((tmp / "body").read_text())
        require(set(sent) == {"body"} and sent["body"].strip() == body.strip(), case)
    else:
        require(not output.exists() and not (tmp / "review.sarif").exists(), case)
    print(name, case, VERDICTS[expected], expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    for template in ("pr-comment", "sarif", "cost-gate"):
        spec = workflow(template)
        for label, code in (
            ("equal", 0),
            ("cost", 1),
            ("late", 1),
            ("missing", 2),
            ("green-retry", 1),
        ):
            with tempfile.TemporaryDirectory(prefix="workflow check ") as folder:
                simulate(args.capture, template, spec, label, code, Path(folder))
