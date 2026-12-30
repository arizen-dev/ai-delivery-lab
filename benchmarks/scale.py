"""Replay a deterministic JSONL stream through the installed review-pr handler."""

import argparse
import hashlib
import io
import json
import resource
import sys
import tempfile
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from time import perf_counter_ns

from ai_delivery.review import review_pr

# Independent expected exit and finding codes, in input order. The record after
# truncated JSON is deliberately clean. A malformed line must not eat its neighbor.
PLAN = (
    ("equal", 0, ()),
    ("truncated", 2, (("metrics-record", 2),)),
    ("recovered", 0, ()),
    ("duplicate-key", 2, (("metrics-record", 2),)),
    ("bad-utf8", 2, (("metrics-record", 2),)),
    ("one-cent", 1, (("cost_cents", 1),)),
    ("one-ns", 1, (("latency_ns", 1),)),
    ("over-and-missing", 1, (("cost_cents", 1), ("latency_ns", 2))),
    ("wrong-build", 1, (("metrics-binding", 1),)),
    ("missing", 2, (("latency_ns", 2),)),
)
LABELS = ("PASS", "HOLD", "INCONCLUSIVE")


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def setup(work):
    args = argparse.Namespace(
        patch=work / "change.patch",
        baseline=work / "baseline.xml",
        artifact=work / "build",
        report=work / "result.xml",
        binding=work / "binding.json",
        metrics=work / "metrics.json",
        earlier=[],
        attempts=1,
        max_retries=0,
        protect=[],
        max_slowdown_ms=1,
        max_cost_increase_cents=3,
        max_latency_increase_ms=25,
        format="pr-comment",
        inject=None,
        html=None,
    )
    args.patch.write_bytes(
        b"diff --git a/limit b/limit\n--- a/limit\n+++ b/limit\n@@ -1 +1 @@\n-1\n+2\n"
    )
    args.artifact.write_bytes(b"2\n")
    for path, ms in ((args.baseline, 100), (args.report, 101)):
        path.write_bytes(
            f'<testsuite tests="1"><testcase classname="gate" name="limit" time="0.{ms}"/></testsuite>\n'.encode()
        )
    binding = {
        f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
        for key, path in (
            ("patch", args.patch),
            ("artifact", args.artifact),
            ("junit", args.report),
        )
    }
    args.binding.write_bytes(encode(binding))
    return args, hashlib.sha256(args.baseline.read_bytes()).hexdigest(), binding


def record(index, baseline, binding):
    case = PLAN[index % len(PLAN)][0]
    before = {
        "junit_sha256": baseline,
        "cost_cents": index,
        "latency_ns": 10_000_000 + index,
    }
    after = {
        **binding,
        "junit_sha256": [binding["junit_sha256"]],
        "cost_cents": index + 3,
        "latency_ns": 35_000_000 + index,
    }
    if case == "recovered":
        after["cost_cents"] = index
    if case in ("one-cent", "over-and-missing"):
        after["cost_cents"] += 1
    if case == "one-ns":
        after["latency_ns"] += 1
    if case in ("missing", "over-and-missing"):
        del after["latency_ns"]
    if case == "wrong-build":
        after["artifact_sha256"] = "0" * 64
    line = encode({"baseline": before, "current": after})
    if case == "truncated":
        return line[:-1]
    if case == "duplicate-key":
        return b'{"baseline":null,' + line[1:]
    if case == "bad-utf8":
        return line.replace(b"current", b"cur\xffent")
    return line


def assess(args):
    with redirect_stdout(io.StringIO()) as buffer:
        code = review_pr(args)
    doc = json.loads(buffer.getvalue())
    return (
        code,
        doc["exit_code"],
        doc["verdict"],
        tuple((finding["rule"], finding["code"]) for finding in doc["findings"]),
    )


def measure(work, count):
    args, baseline, binding = setup(work)
    dataset = work / "metrics.jsonl"
    with dataset.open("xb") as stream:
        for index in range(count):
            stream.write(record(index, baseline, binding) + b"\n")

    outcomes, durations = Counter(), []
    inputs, results = hashlib.sha256(), hashlib.sha256()
    errors = 0
    first = None
    with dataset.open("rb") as stream:
        for index, line in enumerate(stream):
            inputs.update(line)
            case, code, findings = PLAN[index % len(PLAN)]
            start = perf_counter_ns()
            args.metrics.write_bytes(line)
            observed = assess(args)
            durations.append(perf_counter_ns() - start)
            if observed != (code, code, LABELS[code], findings):
                errors += 1
                if first is None:
                    first = {"line": index + 1, "case": case, "observed": observed}
            outcomes[observed[2]] += 1
            results.update(encode(observed) + b"\n")
    return {
        "traces": len(durations),
        "outcomes": outcomes,
        "errors": errors,
        "first_error": first,
        "input_sha256": inputs.hexdigest(),
        "decisions_sha256": results.hexdigest(),
        "p95_ns": sorted(durations)[(95 * len(durations) - 1) // 100],
        "python_peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "largest_child_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
    }


def within_limits(result, traces, max_p95_ms, max_rss_kib):
    return (
        result["errors"] == 0
        and result["traces"] == traces
        and result["p95_ns"] <= max_p95_ms * 1_000_000
        and result["python_peak_kib"] + result["largest_child_kib"] <= max_rss_kib
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=int, default=5000)
    parser.add_argument("--max-p95-ms", type=int, default=50)
    parser.add_argument("--max-rss-kib", type=int, default=131072)
    options = parser.parse_args()
    if not sys.platform.startswith("linux"):
        parser.error("Linux required for RSS in KiB")
    if (
        not 1000 <= options.traces <= 5000
        or min(options.max_p95_ms, options.max_rss_kib) < 1
    ):
        parser.error("supply 1000 to 5000 traces and positive integer limits")
    with tempfile.TemporaryDirectory() as directory:
        summary = measure(Path(directory), options.traces)
    summary["limits"] = vars(options)
    summary["passed"] = within_limits(summary, **vars(options))
    print(json.dumps(summary, sort_keys=True))
    raise SystemExit(0 if summary["passed"] else 1)
