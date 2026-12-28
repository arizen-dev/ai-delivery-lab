"""Lost reply after Blue v2. Synthetic history only, no durable receiver."""

import json
from copy import deepcopy
from hashlib import sha256
from types import MappingProxyType

import journey
import skills


def expected(version):
    data = json.dumps(skills.APPROVED[version].files, separators=(",", ":")).encode()
    return {"team": "blue", "version": version, "digest": sha256(data).hexdigest()}


# This one exercise has a trusted submission and a separate compensating job.
ORIGINAL = MappingProxyType({"job": "blue-release-1", **expected("v2")})
ROLLBACK = MappingProxyType({"job": "blue-rollback-1", **expected("v1")})


def lost_reply():
    """Retain receiver and billing observations, withholding the caller's reply."""
    record = journey.run()
    release = record["releases"]["blue"]
    undo = record["rollback"]["by_team"]["blue"]
    job = ORIGINAL["job"]
    return {
        "reply": None,
        "receiver": [{"job": job, **release["receipt"]}],
        "rollback": {
            "reverses": {"job": job, **undo["reverses"]},
            "receipt": {"job": ROLLBACK["job"], **undo["receipt"]},
        },
        "ledger": [
            {
                "job": job,
                "team": release["request"]["team"],
                "version": release["request"]["version"],
                "digest": release["approved_digest"],
            }
        ],
        "pins": record["final_pins"].copy(),
    }


def reconcile(request, history):
    """Manual checklist. Read-only even on success. Never authorizes a send."""
    if (
        isinstance(history, dict)
        and request == ORIGINAL
        and history.get("reply") in (None, ORIGINAL)
        and history.get("receiver") == [ORIGINAL]
        and history.get("ledger") == [ORIGINAL]
        and history.get("rollback") == {"reverses": ORIGINAL, "receipt": ROLLBACK}
        and history.get("pins") == {"blue": "v1", "coral": "v2"}
    ):
        return "ALREADY_APPLIED"
    return "HOLD"


def blind_retry(history):
    """Unsafe comparator. Actually reapply the bundle and bill the same job."""
    receipt = journey.apply_release(history["pins"], "blue", "v2", skills.bundle("v2"))
    history["receiver"].append({"job": ORIGINAL["job"], **receipt})
    history["ledger"].append(ORIGINAL.copy())


def counts(history):
    # One fictional charge unit per Blue v2 execution. Rollback is a separate job.
    return {
        "blue_v2_releases": len(history["receiver"]),
        "blue_v2_charges": len(history["ledger"]),
        "pins": history["pins"].copy(),
    }


def compare():
    history = lost_reply()
    unsafe = deepcopy(history)
    blind_retry(unsafe)
    missing = deepcopy(history)
    missing["receiver"].clear()
    conflict = deepcopy(history)
    conflict["ledger"][0]["team"] = "coral"
    return {
        "original": ORIGINAL.copy(),
        "reply": history["reply"],
        "rollback": history["rollback"],
        "before": counts(history),
        "manual": [
            dict(verdict=reconcile(ORIGINAL, history), **counts(history))
            for _ in range(2)
        ],
        "blind_retry": counts(unsafe),
        "missing_receipt": reconcile(ORIGINAL, missing),
        "conflicting_charge": reconcile(ORIGINAL, conflict),
        "next": "Release owner reconciles gaps. Any new release needs fresh authority.",
    }


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
