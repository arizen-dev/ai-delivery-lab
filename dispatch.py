"""Compare two matched dispatch teams and their pooled result. Costs are cents."""

from rollout import decide, pilot, window


def compare(priority, *, missing_rework=False):
    """Allocate 92 acceptances across two groups of 50 eligible jobs."""
    if type(priority) is not int or not 42 <= priority <= 50:
        raise ValueError("each team can accept at most 50 jobs")

    def assisted(accepted, missing=False):
        # The complete example budgets 900 cents per acceptance, including
        # 2,000 each for review and rework. Never impute an unobserved bill.
        return window(accepted, accepted * 900 - 4000, 2000, None if missing else 2000)

    def combine(left, right):
        return {
            key: None if value is None or right[key] is None else value + right[key]
            for key, value in left.items()
        }

    before = window(48, 44000, 2000, 2000), window(40, 36000, 2000, 2000)
    after = assisted(priority, missing_rework), assisted(92 - priority)
    results = {}
    for team, eligible, baseline, trial in (
        ("Priority", 50, before[0], after[0]),
        ("Routine", 50, before[1], after[1]),
        ("Combined", 100, combine(*before), combine(*after)),
    ):
        row = pilot(team, "Dispatch", eligible, True, baseline, trial)
        row["eligible"] = eligible
        results[team] = decide(row)
    return results


def describe(arm):
    total = arm["total_cents"]
    cost = "unknown" if total is None else f"${total / 100:.2f}"
    return f"{arm['accepted']} accepted, {cost} total"


if __name__ == "__main__":
    for priority, missing in ((46, False), (48, False), (48, True)):
        print(f"Priority {priority} | rework {'missing' if missing else 'observed'}")
        for team, result in compare(priority, missing_rework=missing).items():
            print(
                team,
                describe(result["baseline"]) + " -> " + describe(result["ai"]),
                result["decision"],
                *result["reasons"],
                sep=" | ",
            )
