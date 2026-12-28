"""One fictional decision review. This module never deploys a version."""

import skills
from rollout import decide, pilot, window


def scenario():
    # A matched window includes manual fallback. Costs are fictional cents.
    base = window(90, 72000, 12000, 6000)
    for team, used, result in [
        ("blue", 96, window(88, 54000, 25000, 9000)),
        ("coral", 65, window(92, 58000, 18000, 6800)),
        ("jade", 79, window(93, 56000, 16000, None)),
        ("violet", 82, window(94, 58000, 18000, 6000, incidents=1)),
    ]:
        row = pilot(team, "Change review", used, True, base.copy(), result)
        row["eligible"] = 100
        yield row


def summary():
    for row in scenario():
        outcome = decide(row)
        cents = outcome["ai"]["cents_per_accepted"]
        unit = "unknown" if cents is None else f"${float(cents) / 100:.2f}"
        print(
            row["unit"],
            f"{row['used']}/100 used",
            row["ai"]["accepted"],
            "accepted",
            unit,
            outcome["decision"],
            *outcome["reasons"],
            sep=" | ",
        )
    _, (_, _, prior), (_, global_revert, local) = skills.compare()
    for name, pins in (("global", global_revert), ("scoped", local)):
        print(
            name, "rollback changes", ", ".join(t for t in prior if prior[t] != pins[t])
        )


if __name__ == "__main__":
    summary()
