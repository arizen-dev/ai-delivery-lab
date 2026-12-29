"""One verdict per team. Approvals and scans belong to their enclosing receipt."""

from collections import defaultdict
from datetime import timedelta

from .inputs import instant, token

VERDICTS = ("PASS", "HOLD", "INCONCLUSIVE")


def valid_pins(pins):
    return (
        isinstance(pins, dict)
        and bool(pins)
        and all(token(k) and token(v) for k, v in pins.items())
    )


def validate(policy):
    if not isinstance(policy, dict) or set(policy) != {"teams", "max_age_minutes"}:
        raise ValueError("policy needs teams and max_age_minutes")
    teams, age = policy["teams"], policy["max_age_minutes"]
    if not isinstance(teams, dict) or not teams or type(age) is not int or age <= 0:
        raise ValueError("expected team policies and a positive integer age limit")
    for team, rule in teams.items():
        if (
            not token(team)
            or not isinstance(rule, dict)
            or set(rule) != {"approvers", "skills", "build"}
        ):
            raise ValueError("each team needs approvers, skills and build")
        by = rule["approvers"]
        if not (
            isinstance(by, list)
            and by
            and all(map(token, by))
            and len(by) == len(set(by))
            and valid_pins(rule["skills"])
            and token(rule["build"])
        ):
            raise ValueError("invalid team policy or empty pins")
    return teams, timedelta(minutes=age)


def assess(rule, rows, at, lifetime):
    if not rows:
        return 2, "missing receipt"
    if len(rows) != 1:
        return 1, "conflicting or duplicate receipts"
    row = rows[0]
    holds, gaps = [], []
    if set(row) - {"team", "build", "skills", "approval", "scan"}:
        gaps.append("unexpected receipt fields")
    for name, valid in (("skills", valid_pins), ("build", token)):
        if not valid(row.get(name)):
            gaps.append(f"missing or invalid {name}")
        elif row[name] != rule[name]:
            holds.append(f"{name} mismatch")
    for name, outcome in (("approval", "approved"), ("scan", "passed")):
        event = row.get(name)
        if not isinstance(event, dict):
            gaps.append(f"missing {name}")
            continue
        required = {outcome, "at"}
        if name == "approval":
            required.add("by")
            if not token(event.get("by")):
                gaps.append("missing approver")
            elif event["by"] not in rule["approvers"]:
                holds.append("unapproved reviewer")
        if set(event) - required:
            gaps.append(f"unexpected {name} fields")
        if event.get(outcome) is False:
            holds.append(f"{name} failed")
        elif event.get(outcome) is not True:
            gaps.append(f"unknown {name} outcome")
        try:
            age = at - instant(event.get("at"))
        except ValueError:
            gaps.append(f"unknown {name} time")
        else:
            if age < timedelta(0) or age >= lifetime:
                holds.append(f"{name} outside validity window")
    return (1 if holds else 2 if gaps else 0), ", ".join(
        holds + gaps
    ) or "pins, approval and scan match"


def check(policy, receipts, at):
    teams, lifetime = validate(policy)
    if type(receipts) is not list:
        raise ValueError("expected a receipt array")
    grouped = defaultdict(list)
    codes = set()
    for row in receipts:
        if not isinstance(row, dict) or not token(row.get("team")):
            codes.add(2)
            print("INCONCLUSIVE | receipt without a team")
        elif row["team"] not in teams:
            codes.add(1)
            print("HOLD | receipt outside team policy")
        else:
            grouped[row["team"]].append(row)
    for team, rule in teams.items():
        code, reason = assess(rule, grouped[team], at, lifetime)
        print(f"{team} | {VERDICTS[code]} | {reason}")
        codes.add(code)
    code = 1 if 1 in codes else 2 if 2 in codes else 0
    print(f"Release | {VERDICTS[code]}")
    return code
