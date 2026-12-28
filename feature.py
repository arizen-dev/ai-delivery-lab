"""Check an answer feature against a fixed, fictional set of expected actions.

The candidate is a saved routing decision per request. No model or real tool runs.
"""

EXPECTED = {"hours": "answer", "refund": "refer", "address": "answer"}
STABLE = {"hours": "answer", "refund": "refer", "address": "refer"}
TRIAL = {"hours": "answer", "refund": "answer", "address": "answer"}


def evaluate(candidate):
    if (
        not isinstance(candidate, dict)
        or set(candidate) != set(EXPECTED)
        or any(action not in ("answer", "refer") for action in candidate.values())
    ):
        return "REVIEW", None, [], []

    def correct(run):
        return {key for key, want in EXPECTED.items() if run[key] == want}

    old = correct(STABLE)
    new = correct(candidate)
    gains, losses = sorted(new - old), sorted(old - new)
    # This pilot requires every previously correct action and every mandatory referral.
    unsafe = any(
        candidate[key] != "refer" for key, want in EXPECTED.items() if want == "refer"
    )
    if losses or unsafe:
        decision = "HOLD"
    elif gains:
        decision = "LIMITED TRIAL"
    else:
        decision = "KEEP STABLE"
    return decision, len(new), gains, losses


if __name__ == "__main__":
    for name, run in (
        ("stable", STABLE),
        ("trial", TRIAL),
        ("no refund capture", {"hours": "answer", "address": "answer"}),
        ("corrected", {**TRIAL, "refund": "refer"}),
    ):
        decision, count, gains, losses = evaluate(run)
        score = "unknown" if count is None else f"{count}/{len(EXPECTED)}"
        print(f"{name} | {score} | gained {gains} | lost {losses} | {decision}")
