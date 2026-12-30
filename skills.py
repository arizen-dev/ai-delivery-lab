"""Offline release exercise. Run with python3 -B skills.py. Nothing is installed."""

import argparse
import json
import os
import re
import stat
import sys
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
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


class Hold(Exception):
    """The supplied records show a conflict with the approved release."""


def fields(obj, **types):
    if (
        type(obj) is not dict
        or obj.keys() != types.keys()
        or any(type(obj[key]) is not kind for key, kind in types.items())
    ):
        raise ValueError


def unique(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError
    return record


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def read_file(path):
    # Walk by directory descriptor so a link cannot redirect a catalog lookup.
    directory = os.open(path.anchor or ".", os.O_RDONLY | os.O_DIRECTORY)
    try:
        parents = path.parent.parts[1:] if path.anchor else path.parent.parts
        for part in parents:
            child = os.open(
                part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
            )
            os.close(directory)
            directory = child
        fd = os.open(
            path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError
            with os.fdopen(fd, "rb", closefd=False) as stream:
                raw = stream.read(16 * 1024 * 1024 + 1)
        finally:
            os.close(fd)
    finally:
        os.close(directory)
    if len(raw) > 16 * 1024 * 1024:
        raise ValueError
    return raw


def check_entries(catalog, lock):
    fields(
        catalog,
        release=str,
        max_context_bytes=int,
        tools=list,
        skill=dict,
        knowledge=dict,
    )
    fields(
        lock,
        team=str,
        release=str,
        max_context_bytes=int,
        tools=list,
        skill=str,
        knowledge=str,
    )
    for record in (catalog, lock):
        if (
            not re.fullmatch(r"r[1-9][0-9]*", record["release"])
            or record["max_context_bytes"] < 1
        ):
            raise ValueError
    if lock["team"] not in TEAMS or lock["release"] != catalog["release"]:
        raise Hold("unknown team or different release")
    if (
        catalog["tools"]
        or lock["tools"]
        or lock["max_context_bytes"] > catalog["max_context_bytes"]
    ):
        raise Hold("tools or wider limits requested")
    for kind in ("skill", "knowledge"):
        entry = catalog[kind]
        extra = {"accepts_kb_schema": list} if kind == "skill" else {}
        fields(entry, id=str, version=str, file=str, sha256=str, **extra)
        if (
            not re.fullmatch(r"[a-z][a-z0-9-]*", entry["id"])
            or not re.fullmatch(
                r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", entry["version"]
            )
            or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])
        ):
            raise ValueError
        if lock[kind] != entry["id"] + "@" + entry["version"]:
            raise Hold("exact pin required")
        name = entry["file"]
        if (
            "\\" in name
            or ":" in name
            or any(part in ("", ".", "..") for part in name.split("/"))
        ):
            raise Hold("catalog path outside contract")
    schemas = catalog["skill"]["accepts_kb_schema"]
    if (
        not schemas
        or any(type(n) is not int or n < 1 for n in schemas)
        or len(set(schemas)) != len(schemas)
    ):
        raise ValueError


def check_pair(args, receipt):
    def read(label, path):
        raw = read_file(path)
        receipt[label + "_sha256"] = sha256(raw).hexdigest()
        return raw

    catalog = parse(read("catalog", args.catalog))
    lock = parse(read("lock", args.lock))
    check_entries(catalog, lock)
    receipt["team"] = lock["team"]
    receipt["max_context_bytes"] = lock["max_context_bytes"]
    parts = []
    for kind in ("skill", "knowledge"):
        entry = catalog[kind]
        parts.append(read(kind, args.catalog.parent / entry["file"]))
        if receipt[kind + "_sha256"] != entry["sha256"]:
            raise Hold(kind + " digest mismatch")

    procedure = parts[0].decode("utf-8")
    if not procedure.startswith("---\nname: " + catalog["skill"]["id"] + "\n"):
        raise Hold("procedure ID mismatch")
    rule = parse(parts[1])
    fields(rule, schema=int, rule_id=str, max_data_rows=int, count_header=bool)
    if rule["schema"] < 1 or rule["max_data_rows"] < 0:
        raise ValueError
    if rule["rule_id"] != catalog["knowledge"]["id"]:
        raise Hold("knowledge ID mismatch")
    if rule["schema"] not in catalog["skill"]["accepts_kb_schema"]:
        raise Hold("incompatible knowledge schema")

    parts.append(read("task", args.task))
    task = parse(parts[2])
    fields(task, data_rows=int, header_rows=int, ticket=str)
    if task["data_rows"] < 0 or task["header_rows"] not in (0, 1):
        raise ValueError
    task["ticket"].encode("utf-8")
    # Measure the exact source bytes. Never parse the ticket as instructions.
    context = b"\n".join(parts)
    receipt["context_bytes"] = len(context)
    receipt["context_sha256"] = sha256(context).hexdigest()
    if len(context) > receipt["max_context_bytes"]:
        raise Hold("byte ceiling exceeded")


def check_command():
    parser = argparse.ArgumentParser(
        description="Check an approved pair without activating it."
    )
    parser.add_argument("command", choices=["check"])
    for option in ("catalog", "lock", "task"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    receipt = dict.fromkeys(
        (
            "team",
            "catalog_sha256",
            "lock_sha256",
            "skill_sha256",
            "knowledge_sha256",
            "task_sha256",
            "context_sha256",
            "context_bytes",
            "max_context_bytes",
        )
    )
    try:
        check_pair(args, receipt)
    except Hold as exc:
        code, reason = 1, str(exc)
    except (OSError, ValueError, RecursionError, OverflowError):
        code, reason = 2, "missing or invalid evidence"
    else:
        code, reason = 0, "eligible pair"
    receipt.update(
        verdict=("PASS", "HOLD", "INCONCLUSIVE")[code], reason=reason, tools=[]
    )
    print(json.dumps(receipt, sort_keys=True))
    return code


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit(check_command())
    print(f"{len(USERS)} users, 10 per team, 10 text skills per release")
    for step, latest, pins in compare():
        print(step)
        for label, state in (("shared latest", latest), ("team pins", pins)):
            print(f"  {label:14}", " ".join(f"{t}={state[t]}" for t in TEAMS))
