"""Synthetic matched pilot windows. One decision per workflow, never automatic rollout.

Both arms cover the same eligible cases under one acceptance standard. The AI
arm includes manual fallback. Direct costs include labor and tools, excluding
separately metered review and rework. Incidents here are safety breaches.
"""

from fractions import Fraction


def window(accepted, direct_cents, review_cents, rework_cents, incidents=0):
    return {
        "accepted": accepted,
        "direct_cents": direct_cents,
        "review_cents": review_cents,
        "rework_cents": rework_cents,
        "incidents": incidents,
    }


def pilot(unit, workflow, used, approved, baseline, ai):
    return {
        "version": "pilot_v1",
        "unit": unit,
        "workflow": workflow,
        "eligible": 1000,
        "used": used,
        "approved": approved,
        "baseline": baseline,
        "ai": ai,
    }


PILOTS = (
    pilot(
        "Finance",
        "Invoice matching",
        760,
        True,
        window(930, 450000, 30000, 31500),
        window(950, 315000, 50000, 15000),
    ),
    pilot(
        "Service",
        "Returns triage",
        980,
        True,
        window(960, 400000, 50000, 30000),
        window(880, 290000, 170000, 112000),
    ),
    pilot(
        "Logistics",
        "Dispatch exceptions",
        830,
        None,
        window(900, 520000, 12000, 8000),
        window(920, 300000, 35000, None),
    ),
    pilot(
        "Finance",
        "Refund routing",
        900,
        True,
        window(940, 450000, 15000, 5000),
        window(970, 320000, 8000, 11500, 1),
    ),
)


def decide(row):
    """Return exact cents per accepted case. Unknown metrics stay unknown."""
    if not isinstance(row, dict) or row.get("version") != "pilot_v1":
        raise ValueError("unsupported pilot version")
    for field in ("unit", "workflow"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise ValueError(field)
    stop, review = [], []

    def count(source, key, prefix="", maximum=None):
        value = source.get(key)
        if value is None:
            review.append("missing " + prefix + key)
        elif (
            type(value) is not int
            or value < 0
            or (maximum is not None and value > maximum)
        ):
            raise ValueError(prefix + key)
        return value

    eligible = count(row, "eligible")
    used = count(row, "used", maximum=eligible)
    if eligible == 0:
        review.append("no eligible cases")
    elif used == 0:
        review.append("no AI use")
    approved = row.get("approved")
    if approved is None:
        review.append("owner approval pending")
    elif type(approved) is not bool:
        raise ValueError("approved")
    elif not approved:
        stop.append("owner declined")

    result = {}
    for arm in ("baseline", "ai"):
        data = row.get(arm)
        if data is None:
            data = {}
        if not isinstance(data, dict):
            raise ValueError(arm)  # noqa: TRY004 - invalid records use ValueError throughout
        accepted = count(data, "accepted", arm + ".", eligible)
        incidents = count(data, "incidents", arm + ".")
        if incidents:
            (stop if arm == "ai" else review).append(f"{arm} safety incident")
        costs = [
            count(data, key, arm + ".")
            for key in ("direct_cents", "review_cents", "rework_cents")
        ]
        total = None if None in costs else sum(costs)
        unit_cost = (
            Fraction(total, accepted) if accepted and total is not None else None
        )
        result[arm] = {
            "accepted": accepted,
            "incidents": incidents,
            "total_cents": total,
            "cents_per_accepted": unit_cost,
        }

    before, after = result["baseline"], result["ai"]
    b, a = before["accepted"], after["accepted"]
    old, new = before["cents_per_accepted"], after["cents_per_accepted"]
    if b == 0:
        review.append("no baseline acceptances")
    if a == 0 and eligible:
        stop.append("no AI-arm acceptances")
    elif a is not None and b is not None and a < b:
        stop.append("fewer accepted outcomes")
    if old is not None and new is not None:
        if new > old:
            stop.append("higher cost per acceptance")
        elif new == old and a == b:
            review.append("no measured improvement")
    result["decision"] = "STOP" if stop else "REVIEW" if review else "CONTINUE"
    result["reasons"] = stop + review or [
        "approved, no reported incident, improved on measured outcomes"
    ]
    return result


def main():
    for row in PILOTS:
        result = decide(row)
        print(
            f"{row['version']} | {row['unit']} / {row['workflow']} | "
            f"AI use {row['used']}/{row['eligible']} | approved={row['approved']}"
        )
        for arm in ("baseline", "ai"):
            stats = result[arm]
            cost = stats["cents_per_accepted"]
            per = "unknown" if cost is None else f"{float(cost):.2f}"
            print(
                f"  {arm} accepted={stats['accepted']} total_cents={stats['total_cents']} "
                f"cents/accepted={per} incidents={stats['incidents']}"
            )
        print(result["decision"], " | ".join(result["reasons"]))


if __name__ == "__main__":
    main()
