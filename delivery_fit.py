"""Compare trusted importer edits and illustrative costs. No external model."""

import argparse

import replay
import rollout


def compare(rework=100, test_edit=False):
    # The mechanical fix applies only to this known preimage and approved rule.
    if replay.CURRENT.count("n < 100") != 1:
        raise ValueError("inspect the changed validator")
    mechanical = replay.CURRENT.replace("n < 100", "n <= 100")
    proposed = (
        (replay.CURRENT, replay.FIX_TEST)
        if test_edit
        else (replay.FIX_CODE, replay.TEST)
    )
    options = [
        ("manual", "def accepts(n):\n    return n <= 100\n", replay.TEST, 900, 300, 0),
        ("rule", mechanical, replay.TEST, 500, 300, 0),
        ("assisted", *proposed, 200, 400, rework),
    ]
    rows = {}
    for name, code, tests, direct, review, redo in options:
        green, observed = replay.run(code, tests)
        quality = replay.review(observed, "up to 100")
        accepted = int(green and quality == "MATCH")
        rows[name] = (green, quality, rollout.window(accepted, direct, review, redo))

    # Compare against the cheaper accepted alternative, including its review.
    valid = [name for name in ("manual", "rule") if rows[name][2]["accepted"]]
    if not valid:
        raise ValueError("no accepted baseline")
    baseline = min(valid, key=lambda n: total(rows[n][2]))
    trial = rollout.pilot(
        "Imports", "Boundary fix", 1, True, rows[baseline][2], rows["assisted"][2]
    )
    trial["eligible"] = 1
    return rows, baseline, rollout.decide(trial)


def total(window):
    parts = [window[k] for k in ("direct_cents", "review_cents", "rework_cents")]
    return None if None in parts else sum(parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    costs = parser.add_mutually_exclusive_group()
    costs.add_argument("--rework-cents", type=int, default=100)
    costs.add_argument("--missing-rework", action="store_true")
    parser.add_argument("--test-edit", action="store_true")
    args = parser.parse_args()
    if args.rework_cents < 0:
        parser.error("rework must be nonnegative")
    rows, baseline, result = compare(
        None if args.missing_rework else args.rework_cents, args.test_edit
    )
    print("route tests owner_check accepted direct_c review_c rework_c total_c")
    for name, (green, check, bill) in rows.items():
        print(
            name,
            "green" if green else "red",
            check,
            bill["accepted"],
            bill["direct_cents"],
            bill["review_cents"],
            bill["rework_cents"] if bill["rework_cents"] is not None else "?",
            total(bill) if total(bill) is not None else "?",
        )
    print(
        "assisted vs", baseline, result["decision"], "|", " | ".join(result["reasons"])
    )
