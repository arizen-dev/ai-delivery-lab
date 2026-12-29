"""Read local exports without contacting a code host or a release service."""

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from .change import check_change
from .inputs import instant, read_json
from .prs import audit, git_rows, github_rows
from .release import check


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
    args = parser.parse_args()
    try:
        if args.command == "audit-prs":
            rows = git_rows if args.format == "git" else github_rows
            return audit(rows(args.export), args.reviewer_ceiling)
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
