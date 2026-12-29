"""Compare a fictional team's pilot costs and required staff takeovers."""

import argparse
import json
from pathlib import Path

import rollout


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def fields(obj, names):
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError(f"expected exactly these fields: {names}")


def ids(values, name):
    if (
        not isinstance(values, list)
        or any(not isinstance(v, str) or not v.strip() for v in values)
        or len(set(values)) != len(values)
    ):
        raise ValueError(f"{name} must contain unique nonblank string IDs")
    return set(values)


def count(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


def compare(case):
    fields(case, "team jobs required deadline used approved baseline ai")
    jobs = ids(case["jobs"], "jobs")
    required = ids(case["required"], "required")
    if not required or not required <= jobs:
        raise ValueError("required must be a nonempty subset of jobs")
    deadline = case["deadline"]
    count(deadline, "deadline")
    count(case["used"], "used")

    windows = {}
    stops, reviews = [], []
    for side in ("baseline", "ai"):
        arm = case[side]
        fields(
            arm, "accepted receipts direct_cents review_cents rework_cents incidents"
        )
        accepted = ids(arm["accepted"], side + ".accepted")
        receipts = arm["receipts"]
        if not accepted <= jobs:
            raise ValueError(f"{side} accepted an off-roster job")
        if not isinstance(receipts, dict) or not receipts.keys() <= required:
            raise ValueError(f"{side} receipts must be keyed by required job")
        count(arm["incidents"], side + ".incidents")
        windows[side] = rollout.window(
            len(accepted),
            arm["direct_cents"],
            arm["review_cents"],
            arm["rework_cents"],
            arm["incidents"],
        )
        defects = stops if side == "ai" else reviews
        for job in case["required"]:
            minute = receipts.get(job)
            label = f"{side} job {json.dumps(job)}"
            if minute is not None:
                count(minute, label + " receipt")
            if job not in accepted:
                defects.append(f"{label} not accepted")
            elif minute is None:
                reviews.append(f"{label} missing receipt")
            elif minute > deadline:
                defects.append(f"{label} late at {minute} (deadline {deadline})")

    row = rollout.pilot(
        case["team"], "takeover", case["used"], case["approved"], **windows
    )
    row["eligible"] = len(jobs)
    economics = rollout.decide(row)
    verdict = economics["decision"]
    if stops:
        verdict = "STOP"
    elif reviews and verdict != "STOP":
        verdict = "REVIEW"
    return economics, verdict, stops + reviews


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(
            args.case.read_text(encoding="utf-8"), object_pairs_hook=unique_object
        )
        economics, verdict, reasons = compare(case)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))

    print("Team", json.dumps(case["team"]), "| economics", economics["decision"])
    print(
        "Required jobs",
        json.dumps(case["required"]),
        "| deadline in minutes",
        case["deadline"],
    )
    for side in ("baseline", "ai"):
        cost = economics[side]["cents_per_accepted"]
        print(
            side,
            "cents per acceptance",
            cost if cost is not None else "unknown",
            "| accepted",
            economics[side]["accepted"],
            "of",
            len(case["jobs"]),
        )
    if economics["decision"] != "CONTINUE":
        reasons.extend(economics["reasons"])
    if not reasons:
        reasons.append(
            "required jobs accepted on time | consider another limited trial"
        )
    print(verdict, "|", " | ".join(reasons))


if __name__ == "__main__":
    main()
