"""Synthetic delivery check. Run python3 -ESB release_policy.py.

compare() returns list[dict] with case, team, version, static, rechecked.
Decisions are ALLOW or HOLD. One row per team plus named boundary cases.
decide(task, repo, artifact, controls, policy) checks one delivery snapshot.
submit(team, version) pins the workflow. Policy.revision is live at delivery.
Approval and Waiver bind task, digest, revision and unit classification. No delivery or Git mutation occurs.
"""

import json
from dataclasses import dataclass, replace
from hashlib import sha256

from org import Team, organization
from skills import APPROVED


def reviewers(author, engineer, policy_owner, requires_exception):
    """Illustrate separation of duties. Identities and eligibility are assumed trusted."""
    if not author or not engineer or author == engineer:
        return False
    if requires_exception:
        return bool(policy_owner) and policy_owner not in (author, engineer)
    return True


@dataclass(frozen=True)
class Task:
    team: str
    repo: str
    actor: str
    version: str


@dataclass(frozen=True)
class Approval:
    task: Task
    digest: str
    reviewer: str
    expires: int
    revision: str
    regulated: bool


@dataclass(frozen=True)
class Waiver:
    task: Task
    owner: str
    expires: int
    digest: str
    revision: str
    regulated: bool
    control: str = "team-smoke"


@dataclass(frozen=True)
class Policy:
    team: Team
    now: int
    approval: Approval | None
    revision: str
    waiver: Waiver | None = None
    revoked_actors: frozenset[str] = frozenset()
    revoked_versions: frozenset[str] = frozenset()


def submit(team, version):
    if version not in APPROVED:
        raise ValueError("unapproved version")
    return Task(team.team, team.repos[0], team.actors[0], version)


def valid_tick(value):
    return type(value) is int and value >= 0


def _active(now, expires):
    return valid_tick(now) and valid_tick(expires) and now < expires


def needs_waiver(task, controls):
    return task.version == "v2" and "team-smoke" not in controls


def decide(task, repo, artifact, controls, policy):
    """Trusted team roster assigns reviewer and policy owner to slots 1 and 2."""
    team, approval = policy.team, policy.approval
    digest = sha256(artifact).hexdigest()
    if (
        policy.revision not in ("p1", "p2")
        or len(team.actors) < 2
        or task.team != team.team
        or task.repo != repo
        or repo not in team.repos
        or task.actor not in team.actors
        or task.actor in policy.revoked_actors
        or task.version not in APPROVED
        or task.version in policy.revoked_versions
        or approval is None
        or approval.task != task
        or approval.reviewer != team.actors[1]
        or approval.reviewer in policy.revoked_actors
        or not reviewers(task.actor, approval.reviewer, None, False)
        or not _active(policy.now, approval.expires)
        or approval.digest != digest
        or approval.revision != policy.revision
        or approval.regulated is not team.regulated
    ):
        return "HOLD"

    # Enterprise and regulated-unit requirements accumulate. Only the team gate
    # admits a waiver. A conflicting waiver cannot weaken a higher tier.
    mandatory = {"protected-ci"}
    if policy.revision == "p2":
        mandatory.add("security-scan")
    if team.regulated:
        mandatory.add("privacy")
    if not mandatory.issubset(controls):
        return "HOLD"
    if needs_waiver(task, controls):
        w = policy.waiver
        if (
            len(team.actors) < 3
            or w is None
            or w.task != task
            or w.control != "team-smoke"
            or w.digest != digest
            or w.revision != policy.revision
            or w.regulated is not team.regulated
            or w.owner != team.actors[2]
            or w.owner in policy.revoked_actors
            or not reviewers(task.actor, approval.reviewer, w.owner, True)
            or not _active(policy.now, w.expires)
        ):
            return "HOLD"
    return "ALLOW"


def compare():
    teams = organization(200)
    pins = {t.team: "v2" for t in teams}
    pending = [submit(t, pins[t.team]) for t in teams]
    t, task = teams[0], pending[0]
    pins[t.team] = "v1"
    artifact = b"synthetic build"
    digest = sha256(artifact).hexdigest()
    all_checks = {"protected-ci", "privacy", "team-smoke"}
    rows = []

    def snapshot(team, job):
        return Policy(
            team,
            1,
            Approval(job, digest, team.actors[1], 5, "p1", team.regulated),
            "p1",
        )

    def case(
        name, job, frozen, *, live=None, repo=None, data=artifact, checks=all_checks
    ):
        # Both paths inspect the delivered bytes, destination and CI observations.
        args = job, repo or job.repo, data, checks
        rows.append(
            {
                "case": name,
                "team": job.team,
                "version": job.version,
                "static": decide(*args, frozen),
                "rechecked": decide(*args, live or replace(frozen, now=2)),
            }
        )

    for team in teams:
        job = submit(team, pins[team.team])
        case("new-task", job, snapshot(team, job))
    base = snapshot(t, task)
    current = replace(base, now=2)
    case("in-flight", task, base)
    case(
        "version-revoked",
        task,
        base,
        live=replace(current, revoked_versions=frozenset({"v2"})),
    )
    case(
        "actor-revoked",
        task,
        base,
        live=replace(current, revoked_actors=frozenset({task.actor})),
    )
    case("wrong-repo", task, base, repo=teams[1].repos[0])
    case("artifact-changed", task, base, data=artifact + b"!")
    case("approval-expired", task, base, live=replace(current, now=5))
    case("approval-revoked", task, base, live=replace(current, approval=None))
    waiver = Waiver(task, t.actors[2], 3, digest, "p1", t.regulated)
    waived = replace(base, waiver=waiver)
    missing = all_checks - {"team-smoke"}
    case("exception-valid", task, waived, checks=missing)
    amended = replace(
        current, revision="p2", approval=replace(base.approval, revision="p2")
    )
    case("mandatory-added", task, base, live=amended)
    case(
        "stale-waiver-policy",
        task,
        waived,
        checks=missing | {"security-scan"},
        live=replace(amended, waiver=waiver),
    )
    changed = artifact + b"!"
    renewed = replace(base.approval, digest=sha256(changed).hexdigest())
    case(
        "stale-waiver-artifact",
        task,
        waived,
        checks=missing,
        data=changed,
        live=replace(current, approval=renewed, waiver=waiver),
    )
    case("exception-expired", task, waived, checks=missing, live=replace(waived, now=3))
    case("exception-revoked", task, waived, checks=missing, live=current)
    case(
        "wrong-scope",
        task,
        replace(base, waiver=replace(waiver, task=pending[1])),
        checks=missing,
    )
    case(
        "missing-owner",
        task,
        replace(base, waiver=replace(waiver, owner="")),
        checks=missing,
    )
    for control in ("protected-ci", "privacy"):
        conflict = replace(base, waiver=replace(waiver, control=control))
        case("missing-" + control, task, conflict, checks=all_checks - {control})
    return rows


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
