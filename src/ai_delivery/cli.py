"""Read local exports without contacting a code host or a release service."""

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from .change import check_change
from .inputs import instant, read_json
from .prs import audit, git_rows, github_rows
from .release import check
from .review import review_pr


def main():
    parser = argparse.ArgumentParser(
        prog="ai-delivery",
        description="Check review load and release evidence offline.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    prs = sub.add_parser(
        "audit-prs", help="compare two merged PR cohorts and review load"
    )
    prs.add_argument("export", type=Path)
    prs.add_argument("--format", choices=("json", "git"), default="json")
    prs.add_argument(
        "--reviewer-ceiling",
        type=int,
        required=True,
        help="maximum PRs per reviewer in this export",
    )
    release = sub.add_parser(
        "check-release", help="check team receipts against pinned builds and skills"
    )
    release.add_argument("policy", type=Path)
    release.add_argument("receipts", type=Path)
    release.add_argument(
        "--at",
        help="ISO timestamp with offset for a historical decision (default: now)",
    )
    change = sub.add_parser(
        "check-change",
        help="inspect a Git patch and JUnit results without applying the patch",
    )
    change.add_argument("patch", type=Path, help="output of git diff")
    change.add_argument("report", type=Path, help="current JUnit XML")
    change.add_argument(
        "--baseline", type=Path, help="prior JUnit XML for the same suite"
    )
    change.add_argument(
        "--protect",
        action="append",
        default=[],
        metavar="PATH",
        help="hold if this exact repository-relative path changed (repeatable)",
    )
    change.add_argument(
        "--binding",
        type=Path,
        help="trusted CI JSON with patch, JUnit and build SHA-256 digests",
    )
    change.add_argument(
        "--artifact",
        type=Path,
        help="approved build file to compare with CI (requires --binding and --baseline)",
    )
    review = sub.add_parser(
        "review-pr", help="write a local Markdown review of all CI attempts to stdout"
    )
    review.add_argument(
        "--format",
        choices=("markdown", "github", "pr-comment", "sarif"),
        default="markdown",
        help="detailed Markdown, job summary, PR comment JSON or SARIF 2.1.0",
    )
    review.add_argument(
        "--html",
        type=Path,
        metavar="NEW_FILE",
        help="also save a private, standalone review with per-report details",
    )
    review.add_argument(
        "--inject",
        choices=("drop-first", "copy-latest", "corrupt-junit", "spoof-retry"),
        help="rehearse a missing, duplicated, truncated or substituted report in memory",
    )
    review.add_argument("patch", type=Path)
    review.add_argument("report", type=Path, help="last attempt, JUnit XML")
    review.add_argument(
        "--binding", type=Path, required=True, help="last attempt, protected CI record"
    )
    review.add_argument(
        "--baseline",
        type=Path,
        required=True,
        help="independent required suite with timings",
    )
    review.add_argument(
        "--artifact", type=Path, required=True, help="file approved for review"
    )
    review.add_argument("--protect", action="append", default=[], metavar="PATH")
    review.add_argument(
        "--earlier",
        nargs=2,
        type=Path,
        action="append",
        default=[],
        metavar=("JUNIT", "BINDING"),
        help="repeat once per earlier attempt in order",
    )
    review.add_argument(
        "--attempts", type=int, required=True, help="total from a trusted CI inventory"
    )
    review.add_argument(
        "--max-retries", type=int, default=0, help="limit on attempts after the first"
    )
    review.add_argument(
        "--max-slowdown-ms",
        type=int,
        required=True,
        help="maximum increase per required test",
    )
    review.add_argument(
        "--metrics",
        type=Path,
        help="trusted baseline and whole-run cost and latency JSON",
    )
    review.add_argument(
        "--max-cost-increase-cents",
        type=int,
        help="allowed increase in total USD cents with --metrics (default 0)",
    )
    review.add_argument(
        "--max-latency-increase-ms",
        type=int,
        help="allowed increase in elapsed milliseconds with --metrics (default 0)",
    )
    args = parser.parse_args()
    if args.command == "review-pr" and (
        args.attempts < 1
        or args.max_retries < 0
        or args.max_slowdown_ms < 0
        or (args.max_cost_increase_cents or 0) < 0
        or (args.max_latency_increase_ms or 0) < 0
    ):
        parser.error("supply a positive attempt count and nonnegative budgets")
    if (
        args.command == "review-pr"
        and args.inject
        and (
            len(args.earlier) + 1 != args.attempts
            or (args.inject != "corrupt-junit" and not args.earlier)
        )
    ):
        parser.error(
            "--inject requires all declared pairs. Only corrupt-junit accepts one attempt."
        )
    try:
        if args.command == "audit-prs":
            rows = git_rows if args.format == "git" else github_rows
            return audit(rows(args.export), args.reviewer_ceiling)
        if args.command == "review-pr":
            return review_pr(args)
        if args.command == "check-change":
            return check_change(
                args.patch,
                args.report,
                args.baseline,
                args.protect,
                binding=args.binding,
                artifact=args.artifact,
            )
        at = instant(args.at) if args.at is not None else datetime.now(UTC)
        return check(read_json(args.policy), read_json(args.receipts), at)
    except (OSError, UnicodeError, OverflowError):
        print("INCONCLUSIVE | check file access, UTF-8 encoding and value bounds")
    except ValueError as exc:
        print("INCONCLUSIVE |", exc)
    return 2


if __name__ == "__main__":
    sys.exit(main())
