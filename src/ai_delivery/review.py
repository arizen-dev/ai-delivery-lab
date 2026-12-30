"""Give a reviewer one local, redacted decision across the recorded attempts."""

import sys

from .change import VERDICTS, inspect_change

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

    issues = []
    retry_count = max(args.attempts, len(runs)) - 1
    hold = retry_count > args.max_retries
    missing = len(runs) != args.attempts
    if missing:
        issues.append("The number of supplied reports differs from the CI inventory.")
    if hold:
        issues.append("The retry count exceeds the limit.")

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
        hold |= result.code == 1
        missing |= result.code == 2

    code = 1 if hold else 2 if missing else 0
    title = f"Pull request evidence · {VERDICTS[code]}"
    action = ACTIONS[code]
    if args.inject:
        title = f"Rehearsal · {args.inject} · {VERDICTS[code]}"
        action = "Repeat without --inject to review the supplied records."
    inventory = (
        f"Reviewed {len(runs)} of {args.attempts} declared reports. "
        f"Retry limit {args.max_retries}. Allowed increase per required test {args.max_slowdown_ms} ms."
    )
    print(f"## {title}\n")
    for paragraph in (inventory, PROVENANCE, *issues):
        print(paragraph, end="\n\n")
    if args.format == "github":
        print("Rows follow input order. Verify job IDs in CI.\n")
        print("| Report | Result | Reason |\n| ---: | --- | --- |")
        for index, result in enumerate(reports, 1):
            print(f"| {index} | {VERDICTS[result.code]} | {result.reason} |")
        print()
    else:
        for index, result in enumerate(reports, 1):
            print(f"**Report {index}** {VERDICTS[result.code]} | {result.reason}")
            for line in result.details:
                print("-", line)
            print()
    print(action)
    print(LIMIT)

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
            print(
                "No complete HTML report. Choose a new writable path.", file=sys.stderr
            )
            # Output trouble cannot erase a known failed check.
            return code or 2
    return code
