"""Give a reviewer one local, redacted decision across the recorded attempts."""

import sys

from .change import VERDICTS, inspect_change
from .review_ci import Finding, budgets, emit

ACTIONS = (
    "Ask the code owner to verify the requirement, approvals and rollback path before merging.",
    "Pause the merge. Investigate the listed failure and retain earlier attempts when testing a repair.",
    "Pause the merge. Reconcile the missing evidence with the CI owner.",
)
PROVENANCE = (
    "Match each report to a distinct attempt in the protected CI history. "
    "A new export of one run can have a different digest."
)
LIMIT = "This local review grants no merge or deployment authority."


def review_pr(args):
    runs = [*args.earlier, (args.report, args.binding)]
    # Rehearse on the reader's view. The inventory and records on disk stay intact.
    if args.inject == "drop-first":
        runs.pop(0)
    elif args.inject == "copy-latest":
        runs[0] = runs[-1]
    elif args.inject == "spoof-retry":
        # The first job's independent binding survives the XML substitution.
        runs[0] = (runs[-1][0], runs[0][1])

    findings = []
    if len(runs) != args.attempts:
        findings.append(
            Finding(
                "attempt-count",
                2,
                "The number of supplied reports differs from the CI inventory.",
            )
        )
    if max(args.attempts, len(runs)) - 1 > args.max_retries:
        findings.append(Finding("retry-limit", 1, "The retry count exceeds the limit."))

    issues = [f.message for f in findings]
    seen = set()
    reports = []
    for number, (report, binding) in enumerate(runs, 1):
        result = inspect_change(
            args.patch,
            report,
            args.baseline,
            args.protect,
            binding=binding,
            artifact=args.artifact,
            max_slowdown_ms=args.max_slowdown_ms,
            seen_reports=seen,
            truncate_junit=args.inject == "corrupt-junit" and number == len(runs),
        )
        reports.append(result)
        for code, reasons in ((1, result.holds), (2, result.gaps)):
            for reason in reasons:
                findings.append(
                    Finding(
                        "report-check" if code == 1 else "report-evidence",
                        code,
                        f"Report {number}: {reason}",
                    )
                )

    prior = len(findings)
    metrics = budgets(args, reports, findings)
    issues.extend(f.message for f in findings[prior:])
    code = 1 if any(f.code == 1 for f in findings) else 2 if findings else 0
    inventory = (
        f"Reviewed {len(runs)} of {args.attempts} declared reports. "
        f"Retry limit {args.max_retries}. Allowed increase per required test {args.max_slowdown_ms} ms."
    )
    if metrics is not None:
        for key, row in metrics.items():
            label = "USD cents" if key == "cost_cents" else "ns"
            inventory += (
                f" Whole run ({label}) {row['baseline']} to {row['current']}, "
                f"allowed increase {row['allowance']}."
            )
    title, action = heading(args.inject, code)
    if args.html:
        from .review_html import write_review

        try:
            write_review(
                args.html,
                code,
                title,
                inventory,
                issues,
                reports,
                action,
                PROVENANCE,
                LIMIT,
            )
        except OSError:
            message = "No complete HTML report. Choose a new writable path."
            print(message, file=sys.stderr)
            # Output trouble cannot erase a known failed check.
            code = code or 2
            findings.append(Finding("html-output", 2, message))
            if args.format in ("pr-comment", "sarif"):
                issues.append(message)
                title, action = heading(args.inject, code)

    if args.format in ("pr-comment", "sarif"):
        body = markdown(title, action, inventory, issues, reports, True)
        emit(args.format, code, body, reports, findings, metrics, args)
    else:
        print(
            markdown(
                title, action, inventory, issues, reports, args.format == "github"
            ),
            end="",
        )
    return code


def heading(inject, code):
    if inject:
        return (
            f"Rehearsal · {inject} · {VERDICTS[code]}",
            "Repeat without --inject to review the supplied records.",
        )
    return f"Pull request evidence · {VERDICTS[code]}", ACTIONS[code]


def markdown(title, action, inventory, issues, reports, compact):
    lines = [f"## {title}", ""]
    for paragraph in (inventory, PROVENANCE, *issues):
        lines.extend([paragraph, ""])
    if compact:
        lines.extend(
            [
                "Rows follow input order. Verify job IDs in CI.",
                "",
                "| Report | Result | Reason |",
                "| ---: | --- | --- |",
            ]
        )
        for index, result in enumerate(reports, 1):
            lines.append(f"| {index} | {VERDICTS[result.code]} | {result.reason} |")
        lines.append("")
    else:
        for index, result in enumerate(reports, 1):
            lines.append(
                f"**Report {index}** {VERDICTS[result.code]} | {result.reason}"
            )
            lines.extend(f"- {line}" for line in result.details)
            lines.append("")
    return "\n".join([*lines, action, LIMIT, ""])
