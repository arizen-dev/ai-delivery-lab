"""Two fictional importers share a batch number. All records live in memory."""

import argparse
from hashlib import sha256

from intake import count_records, decision
from rollout import decide, pilot, window


BATCH = "7"
FILE = "item,quantity\n" + "pear,2\n" * 100
# Independent expectation for the approved fixture, not the parser's answer.
EXPECTED = "e5acab18fbeee77ab8d3e528d657e386d4b88b16ceb61f49a68e6c0688e3cb36"


def execute(team, text, header, receiver):
    count = count_records(text, header)
    outcome = decision(count)
    if outcome == "ACCEPT":
        receiver.append((team, BATCH, sha256(text.encode()).hexdigest(), count))
    return outcome


def check(team, receipts):
    """Check one team’s capture. A missing capture says nothing about delivery."""
    if receipts is None:
        return "REVIEW"
    return "CONFIRMED" if receipts == [(team, BATCH, EXPECTED, 100)] else "HOLD"


def lookup(team, receiver):
    return [row for row in receiver if row[:2] == (team, BATCH)]


def validation_only(accepted):
    """Deliberately weak comparator. It counts validations as completions."""
    trial = pilot("Imports", "Batch", 2, True, window(2, 200, 0, 0), window(accepted, 160, 0, 0))
    trial["eligible"] = 2
    return decide(trial)["decision"]


def run(show_only=False):
    receiver = []
    accepted = 0
    for team in ("North", "South"):
        outcome = execute(team, FILE, True, receiver)
        accepted += outcome == "ACCEPT"
        print(team, "validation", outcome)
    print("Bill for two batches: 200 -> 160 cents")
    if not show_only:
        print("Counting validation alone:", validation_only(accepted))
    print("Expected file SHA-256", EXPECTED)
    north = lookup("North", receiver)
    south = lookup("South", receiver)
    # Three observations of the same execution. Only North's capture varies.
    for case, capture in (("A", north), ("B", None), ("C", south)):
        if show_only:
            print(case, "North", capture, "South", south)
        else:
            print(case, "North", check("North", capture), "South", check("South", south))
    if not show_only:
        for _ in range(2):
            print(
                "B lookup", check("North", lookup("North", receiver)),
                "| receiver rows", len(receiver),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="Show captures before grading.")
    run(parser.parse_args().show)
