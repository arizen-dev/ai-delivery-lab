"""Run one arm per fresh process so each has a separate Linux RSS reading."""

import argparse
import resource
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree as ET

from ai_delivery.change import check_change


def plain(patch, report):
    # This control assumes trusted pytest output with unique, completed cases.
    paths = subprocess.check_output(
        ["git", "apply", "--numstat", "-z", "--"], input=patch.read_bytes()
    )
    if not paths or paths.count(b"\0") == 0:
        raise ValueError("expected a Git diff")

    def read():
        root = ET.parse(report).getroot()
        return {
            (row.get("classname"), row.get("name"))
            for row in root.iter("testcase")
            if not any(
                row.find(kind) is not None for kind in ("failure", "error", "skipped")
            )
        }

    prior, current = read(), read()
    print(f"Previously passing {len(prior)} | retained {len(prior & current)}")
    return int(bool(prior - current) or len(prior) != 10_000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("plain", "check"))
    parser.add_argument("patch", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    if not sys.platform.startswith("linux"):
        parser.error("Linux required for RSS in KiB")
    start = time.perf_counter()
    if args.arm == "plain":
        code = plain(args.patch, args.report)
    else:
        code = check_change(args.patch, args.report, args.report, [])
    elapsed = time.perf_counter() - start
    print(
        f"{args.arm} {elapsed:.4f} s | peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB"
    )
    raise SystemExit(code)
