"""Local CI formats and opt-in comparisons across the entire attempt history."""

import json
import re
from dataclasses import asdict, dataclass

from .change import VERDICTS
from .inputs import read_json


@dataclass(frozen=True)
class Finding:
    rule: str
    code: int
    message: str


def _identity(baseline, current, reports):
    """Match the exact bytes inspected, including the order of earlier reports."""
    order = current.get("junit_sha256")
    missing = not isinstance(order, list) or len(order) != len(reports)
    if not isinstance(order, list):
        order = []
    for index, report in enumerate(reports):
        for key, claimed in (
            ("baseline", baseline.get("junit_sha256")),
            ("patch", current.get("patch_sha256")),
            ("artifact", current.get("artifact_sha256")),
            ("junit", order[index] if index < len(order) else None),
        ):
            actual = report.digests.get(key)
            if (
                not actual
                or not isinstance(claimed, str)
                or not re.fullmatch("[0-9a-f]{64}", claimed)
            ):
                missing = True
            elif actual != claimed:
                return Finding(
                    "metrics-binding",
                    1,
                    f"Metrics disagree with the {key} digest for report {index + 1}.",
                )
    if missing:
        return Finding(
            "metrics-binding", 2, "Metrics need a complete, ordered set of digests."
        )


def budgets(args, reports, findings):
    """An absent option disables the gate. An absent observation never means zero."""
    limits = (args.max_cost_increase_cents, args.max_latency_increase_ms)
    if args.metrics is None and limits == (None, None):
        return None
    try:
        data = read_json(args.metrics) if args.metrics else None
    except (ValueError, OSError):
        data = None
    if not isinstance(data, dict) or not all(
        isinstance(data.get(k), dict) for k in ("baseline", "current")
    ):
        findings.append(
            Finding(
                "metrics-record",
                2,
                "Supply --metrics with baseline and current records.",
            )
        )
        return {}
    baseline, current = data["baseline"], data["current"]
    identity = _identity(baseline, current, reports)
    if identity:
        findings.append(identity)
        return {}
    keys = {"cost_cents", "latency_ns", "junit_sha256"}
    if (
        data.keys() - {"baseline", "current"}
        or baseline.keys() - keys
        or current.keys() - keys - {"patch_sha256", "artifact_sha256"}
    ):
        findings.append(
            Finding("metrics-record", 2, "Unexpected fields in the metrics record.")
        )

    observations = {}
    for key, limit, label in (
        ("cost_cents", limits[0] or 0, "Total cost (USD cents)"),
        ("latency_ns", (limits[1] or 0) * 1_000_000, "Elapsed time (ns)"),
    ):
        before, after = baseline.get(key), current.get(key)
        if not all(type(v) is int and 0 <= v < 2**53 for v in (before, after)):
            findings.append(
                Finding(key, 2, f"{label} needs two nonnegative, safe JSON integers.")
            )
            continue
        delta = after - before
        observations[key] = {
            "baseline": before,
            "current": after,
            "delta": delta,
            "allowance": limit,
        }
        if delta > limit:
            findings.append(
                Finding(
                    key,
                    1,
                    f"{label} increased by {delta}, above the allowance of {limit}.",
                )
            )
    return observations


def emit(fmt, code, body, reports, findings, metrics, args):
    """Serialize only facts derived by the checker. Never copy input labels or paths."""
    summary = {
        "verdict": VERDICTS[code],
        "exit_code": code,
        "rehearsal": args.inject,
        "declared_attempts": args.attempts,
        "reports": [
            {"number": n, "verdict": VERDICTS[r.code], "reason": r.reason}
            for n, r in enumerate(reports, 1)
        ],
        "metrics": metrics,
    }
    if fmt == "pr-comment":
        result = dict(
            summary, version=1, body=body, findings=[asdict(f) for f in findings]
        )
    else:
        rules = sorted({f.rule for f in findings})
        run = {
            "tool": {
                "driver": {
                    "name": "ai-delivery",
                    "rules": [{"id": rule} for rule in rules],
                }
            },
            "properties": summary,
            "invocations": [{"executionSuccessful": code != 2, "exitCode": code}],
            "results": [
                {
                    "ruleId": f.rule,
                    "level": "error" if f.code == 1 else "warning",
                    "message": {"text": f.message},
                }
                for f in findings
            ],
        }
        result = {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [run],
        }
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
