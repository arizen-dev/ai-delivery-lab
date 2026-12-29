"""Read a Git patch and JUnit results without applying or executing either input."""

import hashlib
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from .inputs import read_json, read_text, token


def patch_stats(text, describe):
    patch = text.encode()
    headers = [
        line[11:] for line in patch.split(b"\n") if line.startswith(b"diff --git ")
    ]
    if not headers or not patch.startswith(b"diff --git "):
        raise ValueError("supply a nonempty unified git diff")
    # Git strips the first path component by default, even with --no-prefix.
    if any(
        not row.startswith((b"a/", b'"a/')) or not (b" b/" in row or b' "b/' in row)
        for row in headers
    ):
        raise ValueError("generate a root-relative patch with a/ and b/ prefixes")

    # Let Git parse its quoting, counts and binary markers. No index or checkout.
    def parse(directory, *flags):
        result = subprocess.run(
            ["git", "apply", "--numstat", "-z", *flags, "--"],
            check=False,
            input=patch,
            cwd=directory,
            env={
                "PATH": os.defpath,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CEILING_DIRECTORIES": str(Path(directory).parent),
            },
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=15,
        )
        records = result.stdout.split(b"\0")
        if result.returncode or records[-1] or len(records) != len(headers) + 1:
            raise ValueError("Git could not read every change in the patch")
        return [r.split(b"\t", 2) for r in records[:-1]]

    with TemporaryDirectory() as tmp:
        rows = parse(tmp)
        names = {name for _, _, name in rows}
        if b"\nrename from " in patch:
            # Forward numstat only lists the destination. Protect both paths.
            names.update(name for _, _, name in parse(tmp, "--reverse"))
    added = sum(int(a) for a, _, _ in rows if a != b"-")
    removed = sum(int(d) for _, d, _ in rows if d != b"-")
    binary = sum(a == b"-" for a, _, _ in rows)
    describe(f"Patch | files {len(rows)} | +{added} -{removed} | binary {binary}")
    return names


class NoDTD(ET.TreeBuilder):
    def doctype(self, *_):
        raise ValueError("XML document types are unsupported")


@dataclass
class Results:
    cases: dict = field(default_factory=dict)
    elapsed_ns: dict = field(default_factory=dict)
    failed: bool = False
    incomplete: bool = False


def junit(text):
    try:
        root = ET.fromstring(text, parser=ET.XMLParser(target=NoDTD()))
    except (ET.ParseError, LookupError) as exc:
        raise ValueError("invalid JUnit XML") from exc

    result = Results()
    # Read postorder so nested totals can be checked without counting suites twice.
    counts = {}
    for node in reversed(list(root.iter())):
        tag = node.tag.rsplit("}", 1)[-1]
        node.tag = tag
        if tag == "testcase":
            attrs = node.attrib
            name = attrs.get("name")
            key = (attrs.get("classname", ""), name)
            # JUnit durations are decimal seconds. Keep the boundary exact.
            raw = attrs.get("time", "")
            if re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,9})?", raw):
                whole, _, part = raw.partition(".")
                result.elapsed_ns[key] = int(whole) * 1_000_000_000 + int(
                    part.ljust(9, "0")
                )
            outcomes = [child.tag for child in node]
            failure = "failure" in outcomes
            error = "error" in outcomes
            skip = "skipped" in outcomes
            result.failed |= failure or error
            if (
                not token(name)
                or key in result.cases
                or attrs.get("status", "run") not in {"run", "passed"}
                or attrs.get("result", "completed") != "completed"
                or any(
                    kind
                    not in {
                        "failure",
                        "error",
                        "skipped",
                        "system-out",
                        "system-err",
                        "properties",
                    }
                    for kind in outcomes
                )
            ):
                result.incomplete = True
            result.cases[key] = (
                "failed" if failure or error else "skipped" if skip else "passed"
            )
            counts[node] = (1, int(failure), int(error), int(skip))
        elif tag in {"testsuite", "testsuites"}:
            values = [0, 0, 0, 0]
            for child in node:
                if child in counts:
                    for i, count in enumerate(counts[child]):
                        values[i] += count
                elif child.tag not in {"properties", "system-out", "system-err"}:
                    result.incomplete = True
            for key, actual in zip(("tests", "failures", "errors", "skipped"), values):
                declared = node.get(key, "")
                if (
                    key in {"failures", "errors"}
                    and declared.isdecimal()
                    and declared.strip("0")
                ):
                    result.failed = True
                if node.get(key, str(actual)) != str(actual):
                    result.incomplete = True
            if node.get("disabled", "0") != "0":
                result.incomplete = True
            counts[node] = values
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError("need a JUnit suite")
    if not result.cases or len(result.cases) != counts[root][0]:
        result.incomplete = True
    return result


def artifact_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


VERDICTS = ("PASS", "HOLD", "INCONCLUSIVE")


def inspect_change(
    patch,
    report,
    baseline,
    protected,
    *,
    binding=None,
    artifact=None,
    max_slowdown_ms=None,
    seen_reports=None,
    truncate_junit=False,
):
    holds, gaps, details = [], [], []

    bound = binding is not None or artifact is not None
    digests = {}

    def read(label, path, parser, *, key=None):
        try:
            if key is None:
                return parser(path)
            # Hash the same UTF-8 bytes we parse, including the original line endings.
            text = read_text(path)
            if truncate_junit and key == "junit":
                # Drop the last XML character before both the digest and the parser.
                text = text.rstrip()[:-1]
            if bound:
                digests[key] = hashlib.sha256(text.encode()).hexdigest()
            return parser(text)
        except (OSError, ValueError, subprocess.TimeoutExpired, OverflowError):
            gaps.append(f"cannot read {label}")
            return None

    paths = read(
        "Git patch", patch, lambda text: patch_stats(text, details.append), key="patch"
    )
    for name in protected:
        if not token(name) or any(part in {"", ".", ".."} for part in name.split("/")):
            gaps.append("use an exact repository-relative protected path")
        elif paths and os.fsencode(name) in paths:
            holds.append("protected file changed")
            break
    current = read("current JUnit report", report, junit, key="junit")
    if seen_reports is not None and "junit" in digests:
        if digests["junit"] in seen_reports:
            gaps.append("the same report cannot establish two attempts")
        seen_reports.add(digests["junit"])
    prior = (
        read("baseline JUnit report", baseline, lambda path: junit(read_text(path)))
        if baseline
        else None
    )
    if current:
        outcomes = list(current.cases.values())
        details.append(
            f"JUnit | passed {outcomes.count('passed')} | failed {outcomes.count('failed')} | skipped {outcomes.count('skipped')}"
        )
        if current.failed:
            holds.append("test failure or error")
        if current.incomplete:
            gaps.append("ambiguous test identities, outcomes or counts")
        if "skipped" in outcomes:
            gaps.append("skipped tests")
    if prior and prior.incomplete:
        gaps.append("ambiguous baseline")
    if prior and current and not prior.incomplete and not current.incomplete:
        required = {key for key, status in prior.cases.items() if status == "passed"}
        lost = sum(current.cases.get(key) != "passed" for key in required)
        details.append(
            f"Baseline | previously passing {len(required)} | no longer passing {lost}"
        )
        if not required:
            gaps.append("no passing baseline cases")
        if lost:
            holds.append("previously passing test absent or no longer passing")
        if max_slowdown_ms is not None:
            timed = required & prior.elapsed_ns.keys() & current.elapsed_ns.keys()
            over = sum(
                current.elapsed_ns[key] - prior.elapsed_ns[key]
                > max_slowdown_ms * 1_000_000
                for key in timed
            )
            details.append(
                f"Timing | comparable {len(timed)}/{len(required)} | increase above {max_slowdown_ms} ms on {over}"
            )
            if over:
                holds.append("per-test duration budget exceeded")
            if timed != required:
                gaps.append("missing or invalid required durations")
    elif not baseline:
        details.append("Baseline | not supplied")
    if bound:
        if baseline is None:
            gaps.append("supply an independent required suite with --baseline")
        elif prior and current and read("suite identity", baseline, report.samefile):
            gaps.append("current report cannot supply its own required suite")
        elif prior and (prior.failed or "skipped" in prior.cases.values()):
            gaps.append("required baseline must be fully passing")
        if artifact is None:
            gaps.append("supply the approved --artifact")
        else:
            digests["artifact"] = read("approved artifact", artifact, artifact_digest)
        record = read("CI binding", binding, read_json) if binding else None
        fields = ("patch", "junit", "artifact")
        if not isinstance(record, dict):
            gaps.append("supply a CI binding object")
        else:
            if record.keys() - {f"{key}_sha256" for key in fields}:
                gaps.append("unexpected CI binding fields")
            for key in fields:
                digest = record.get(f"{key}_sha256")
                if not isinstance(digest, str) or not re.fullmatch(
                    "[0-9a-f]{64}", digest
                ):
                    gaps.append(f"missing or invalid {key} digest")
                elif digests.get(key) and digest != digests[key]:
                    holds.append(f"{key} digest mismatch")
        details.append("Binding | checking CI patch, JUnit and approved artifact")
    else:
        details.append("Binding | build identity unchecked")
    code = 1 if holds else 2 if gaps else 0
    return code, ", ".join(holds + gaps) or "observed checks passed", details


def check_change(*args, **kwargs):
    code, reason, details = inspect_change(*args, **kwargs)
    for line in details:
        print(line)
    print(VERDICTS[code], "|", reason)
    return code
