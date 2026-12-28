"""One fictional two-team release. Only in-memory skill pins change."""

import argparse
import json
from dataclasses import replace
from hashlib import sha256

import pilot
import release_policy as policy
import rollout
import skills
from org import Team

TEAMS = ("blue", "coral")
CHECKS = {"protected-ci", "team-smoke", "privacy"}


def artifact(version, files):
    """Bind the approval to the sorted file names and content digests."""
    return json.dumps(
        skills.manifest(version, files).files, separators=(",", ":")
    ).encode()


def apply_release(pins, name, version, files):
    skills.deploy(pins, name, version, files)
    return {
        "team": name,
        "digest": sha256(artifact(version, files)).hexdigest(),
        "version": pins[name],
    }


def release(pins, name, files, controls):
    actors = tuple(user for user, team in skills.USERS.items() if team == name)
    team = Team("lab", "review", name, (name + "/review",), actors, False)
    task = policy.submit(team, "v2")
    approved = artifact(task.version, skills.bundle(task.version))
    approval = policy.Approval(
        task, sha256(approved).hexdigest(), actors[1], 5, "p1", team.regulated
    )
    frozen = policy.Policy(team, 1, approval, "p1")
    fresh = replace(frozen, now=2, revision="p2")
    renewed = replace(fresh, approval=replace(approval, revision="p2"))
    build = artifact(task.version, files)

    def check(snapshot, evidence):
        return policy.decide(task, task.repo, build, evidence, snapshot)

    result = {
        "request": {
            "team": name,
            "repo": task.repo,
            "actor": task.actor,
            "version": task.version,
        },
        "reviewer": approval.reviewer,
        "approved_digest": approval.digest,
        "frozen_p1": check(frozen, CHECKS),
        "fresh_p2": check(fresh, CHECKS),
        "security_scan_only": check(fresh, CHECKS | {"security-scan"}),
        "p2_requires": "Reviewer renews approval and CI supplies security-scan.",
        "observed_controls": sorted(controls),
        "renewed_without_scan": check(renewed, CHECKS),
        "delivery": check(renewed, controls),
    }
    if result["delivery"] == "ALLOW":
        result["receipt"] = apply_release(pins, name, task.version, files)
    else:
        result["next"] = "Release engineer checks build and controls with the reviewer."
    return result


def run(*, missing_review=False, builds=None, controls=None, coral_review_cents=None):
    if coral_review_cents is not None:
        if (
            missing_review
            or type(coral_review_cents) is not int
            or coral_review_cents < 0
        ):
            raise ValueError("use a nonnegative Coral review cost or omit review")

    pins = dict.fromkeys(TEAMS, "v1")
    releases = {
        name: release(
            pins,
            name,
            (builds or {}).get(name, skills.bundle("v2")),
            (controls or {}).get(name, CHECKS | {"security-scan"}),
        )
        for name in TEAMS
    }
    applied = pins.copy()
    expansion = {}
    for row in pilot.scenario():
        name = row["unit"]
        if name not in releases or "receipt" not in releases[name]:
            continue
        if name == "coral" and (missing_review or coral_review_cents is not None):
            row = dict(row, ai=dict(row["ai"], review_cents=coral_review_cents))
        outcome = rollout.decide(row)
        for arm in ("baseline", "ai"):
            # Keep whole cents numeric and preserve any fractional cents exactly.
            cost = outcome[arm]["cents_per_accepted"]
            if cost is not None:
                outcome[arm]["cents_per_accepted"] = (
                    cost.numerator if cost.denominator == 1 else str(cost)
                )
        reason = " and ".join(outcome["reasons"])
        outcome["next"] = {
            "STOP": f"Release owner verifies the rollback and investigates {reason}.",
            "REVIEW": (
                "Finance supplies review cost before the director reassesses expansion."
                if "missing ai.review_cents" in outcome["reasons"]
                else f"Director requests review before expansion: {reason}."
            ),
            "CONTINUE": "Director may authorize another limited pilot window.",
        }[outcome["decision"]]
        expansion[name] = outcome

    actions = {}
    for name, outcome in expansion.items():
        if outcome["decision"] == "STOP":
            actions[name] = {
                "reverses": releases[name]["receipt"],
                "receipt": apply_release(pins, name, "v1", skills.bundle("v1")),
                "reasons": outcome["reasons"],
            }
    rollback = None
    if actions:
        rollback = {
            "by_team": actions,
            "shared_revert_if_chosen": dict.fromkeys(applied, "v1"),
            "selective": pins.copy(),
        }
    return {
        "releases": releases,
        "applied_pins": applied,
        "expansion": expansion,
        "rollback": rollback,
        "final_pins": pins,
    }


def summary(record):
    for name, release in record["releases"].items():
        print(
            f"{name} | frozen {release['frozen_p1']} | current {release['fresh_p2']} | renewed with scan {release['delivery']}"
        )
        if name not in record["expansion"]:
            print("  " + release["next"])
            continue
        outcome = record["expansion"][name]
        window = outcome["ai"]
        cost = window["total_cents"]
        charge = "unknown" if cost is None else f"{cost} cents"
        print(
            f"  {window['accepted']} accepted | {charge} | {outcome['decision']} | "
            f"{record['applied_pins'][name]} -> {record['final_pins'][name]}"
        )
        print("  " + outcome["next"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    review = parser.add_mutually_exclusive_group()
    review.add_argument(
        "--missing-review",
        action="store_true",
        help="Omit Coral's review cost from the pilot window.",
    )
    review.add_argument(
        "--coral-review-cents",
        type=int,
        metavar="N",
        help="Set Coral's total review cost in nonnegative cents.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show decisions instead of JSON receipts.",
    )
    args = parser.parse_args()
    if args.coral_review_cents is not None and args.coral_review_cents < 0:
        parser.error("--coral-review-cents must be nonnegative")
    record = run(
        missing_review=args.missing_review, coral_review_cents=args.coral_review_cents
    )
    if args.summary:
        summary(record)
    else:
        print(json.dumps(record, indent=2))
