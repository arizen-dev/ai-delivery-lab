"""Offline release exercise. Run with python3 -B skills.py. Nothing is installed."""

from dataclasses import dataclass
from hashlib import sha256
from types import MappingProxyType

TEAMS = ("amber", "blue", "coral", "jade", "violet")
USERS = {f"{team}-{i:02}": team for team in TEAMS for i in range(1, 11)}


def bundle(version):
    return {
        f"skill-{i:02}.txt": f"Summarize fictional task {i} using {version}.".encode()
        for i in range(1, 11)
    }


@dataclass(frozen=True)
class Manifest:
    version: str
    files: tuple[tuple[str, str], ...]


def manifest(version, files):
    return Manifest(
        version,
        tuple(sorted((name, sha256(data).hexdigest()) for name, data in files.items())),
    )


# Trusted synthetic release inputs, separate from the bytes offered at rollout.
APPROVED = MappingProxyType({v: manifest(v, bundle(v)) for v in ("v1", "v2")})


def deploy(pins, team, version, files):
    if team not in TEAMS:
        raise ValueError("unknown team")
    if version not in APPROVED:
        raise ValueError("unapproved version")
    if manifest(version, files) != APPROVED[version]:
        raise ValueError("manifest mismatch")
    pins[team] = version


def compare():
    pins = dict.fromkeys(TEAMS, "v1")
    yield "start", dict.fromkeys(TEAMS, "v1"), pins.copy()
    for team in TEAMS[1:]:
        deploy(pins, team, "v2", bundle("v2"))
    yield "upgrade except amber", dict.fromkeys(TEAMS, "v2"), pins.copy()
    deploy(pins, "blue", "v1", bundle("v1"))
    yield "rollback blue", dict.fromkeys(TEAMS, "v1"), pins.copy()


if __name__ == "__main__":
    print(f"{len(USERS)} users, 10 per team, 10 text skills per release")
    for step, latest, pins in compare():
        print(step)
        for label, state in (("shared latest", latest), ("team pins", pins)):
            print(f"  {label:14}", " ".join(f"{t}={state[t]}" for t in TEAMS))
