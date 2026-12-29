"""Give a reviewer one local, redacted decision across the recorded attempts."""

import io
from contextlib import redirect_stdout

from .change import check_change


def review_pr(args):
    runs = [*args.earlier, (args.report, args.binding)]
    github = args.format == "github"
    summaries = (
        ["| Report | Result | Reason |", "| ---: | --- | --- |"] if github else []
    )
    issues = []
    seen = set()
    retry_count = max(args.attempts, len(runs)) - 1
    hold = retry_count > args.max_retries
    missing = len(runs) != args.attempts
    if missing:
        issues.append("The number of supplied reports differs from the CI inventory.")
    if hold:
        issues.append("The retry count exceeds the limit.")
    for index, (report, binding) in enumerate(runs, 1):
        output = io.StringIO()
        with redirect_stdout(output):
            code = check_change(
                args.patch,
                report,
                args.baseline,
                args.protect,
                binding=binding,
                artifact=args.artifact,
                max_slowdown_ms=args.max_slowdown_ms,
                seen_reports=seen,
            )
        hold |= code == 1
        missing |= code == 2
        lines = output.getvalue().splitlines()
        # The underlying check prints fixed reasons and counts only.
        if github:
            # check_change ends in "verdict | reason" with no input-derived text.
            summaries.append(f"| {index} | {lines[-1]} |")
        else:
            summaries.append(f"**Report {index}** " + lines[-1])
            summaries.extend("- " + line for line in lines[:-1])
            summaries.append("")

    code = 1 if hold else 2 if missing else 0
    verdict = ("PASS", "HOLD", "INCONCLUSIVE")[code]
    print(f"## Pull request evidence · {verdict}")
    print()
    print(
        f"Reviewed {len(runs)} of {args.attempts} declared reports. "
        f"Retry limit {args.max_retries}. Allowed increase per required test {args.max_slowdown_ms} ms."
    )
    print()
    print(
        "Match each report to a distinct attempt in the protected CI history. "
        "A new export of one run can have a different digest."
    )
    print()
    for issue in issues:
        print(issue)
        print()
    if github:
        print("Rows follow input order. Verify job IDs in CI.\n")
    print("\n".join(summaries))
    if github:
        print()
    print(
        (
            "Ask the code owner to verify the requirement, approvals and rollback path before merging.",
            "Pause the merge. Investigate the listed failure and retain earlier attempts when testing a repair.",
            "Pause the merge. Reconcile the missing evidence with the CI owner.",
        )[code]
    )
    print("This local review grants no merge or deployment authority.")
    return code
