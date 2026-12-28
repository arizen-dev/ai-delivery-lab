"""Synthetic organization v1. Metadata only, no accounts or repositories created."""

from dataclasses import dataclass

SIZES = (100, 500, 1000, 5000, 10000, 12000)


@dataclass(frozen=True)
class Team:
    tenant: str
    unit: str
    team: str
    repos: tuple[str, ...]
    actors: tuple[str, ...]
    regulated: bool


def organization(developers: int) -> tuple[Team, ...]:
    """Ten actors per team. Existing identifiers stay fixed as the org grows."""
    if type(developers) is not int or developers < 10 or developers % 10:
        raise ValueError("use whole teams of ten")
    teams = []
    for i in range(developers // 10):
        tenant = f"tenant-{i % 20:02}"
        unit = f"{tenant}/unit-{(i // 20) % 2}"
        team = f"{unit}/team-{i:04}"
        teams.append(
            Team(
                tenant,
                unit,
                team,
                tuple(f"{team}/repo-{j}" for j in range(2 + i % 4)),
                tuple(f"{team}/dev-{j}" for j in range(10)),
                (i // 20 + i) % 3 == 0,
            )
        )
    return tuple(teams)


if __name__ == "__main__":
    print("developers tenants units teams repositories regulated_teams")
    for n in SIZES:
        org = organization(n)
        print(
            n,
            len({t.tenant for t in org}),
            len({t.unit for t in org}),
            len(org),
            sum(len(t.repos) for t in org),
            sum(t.regulated for t in org),
        )
