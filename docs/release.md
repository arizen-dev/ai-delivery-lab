# From reviewed revision to recoverable release

[Engineering map](map.md) · [Review a change](development.md) · [Decide on expansion](adoption.md)

A build waits in a queue. Its approval expires. Later, the deployment tool times out. These events leave two different questions. **Can this team still install the build? Did the destination already install it?** Check permission before the first write and the receiver’s record before any retry.

## Follow the artifact

Revision A passed review. Revision B changes only the packaging script. The application file still has the same digest, but B can produce a different package. Follow the exact bytes that will reach the destination.

| Handoff | Evidence to keep | Stop or recover |
| --- | --- | --- |
| Source to CI | Repository, full revision, reviewed workflow and dependency lock changes | An unexpected install hook appears. Inspect its source in isolation before granting build access. |
| CI to builder | Protected test results for that revision, build definition and authorized builder | A check belongs to A. Rerun protected checks for B even if one file is identical. |
| Builder to registry | Artifact digest, provenance and resolved inputs | The subject digest differs from the package. Quarantine it and rebuild from the reviewed inputs. |
| Registry to destination | Verified artifact, destination, policy revision, approvals and expiry | A tag moved or approval lapsed. Resolve the digest again and obtain current authority. |
| Destination to operator | Operation ID, receiver receipt, active version and charge | A reply went missing. Look up the original operation before deciding what happened. |

In [SLSA v1.1 provenance](https://slsa.dev/spec/v1.1/provenance), the statement’s subject identifies the artifact. The build definition describes how it was made. The run details identify the builder. Verify the issuer and expected builder, match the subject digest against the package and check the source and build parameters against policy. An unsigned description proves little. Even valid provenance leaves the business rule for a reviewer to check.

For a small release, a person can compare the digest from protected CI at promotion. Automate that comparison if teams start applying it inconsistently. Promote the tested package unchanged. If an environment needs a rebuild, collect new evidence for that output.

## Keep untrusted checks separate from deployment

The [included workflow](../.github/workflows/checks.yml) reads repository contents, pins checkout by commit and runs the exercises. It has no deploy step. Keep unreviewed code away from privileged runners and credentials. Treat issue text as input data. Never splice it into shell commands. Include workflow changes in code review. [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)

These commands run locally with fictional approvals and scans.

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py
python3 -ESB -m unittest -v test_journey test_skills
```

In [the rollout](../journey.py), both teams submit the same v2 bundle. Policy p1 allows it. Under p2, `security_scan_only` and `renewed_without_scan` both hold. Each team needs a fresh approval for its unchanged build and a scan. Swapping approvals fails even with identical bytes. A held team gets no release receipt. The simulation trusts the supplied scan and identities.

## When can approval be withdrawn?

Blue’s v2 files and scan stay the same. Withdraw approval before the p2 check and Blue stays on v1. What if the withdrawal arrives just after `ALLOW`?

Blue installs v2. [The policy check](../journey.py) read a snapshot. [The installer](../skills.py) checks the team, version and file manifest without asking the reviewer again. A fresh policy check would now block the same build. Coral’s version stays unchanged.

For immediate withdrawal, the receiver has to check the grant for this team, policy and build in the transaction that changes the installed version. Order withdrawals against that write. If the withdrawal commits first, refuse installation. If installation commits first, keep the receipt and assess rollback. The lab has no live approval service.

## Choose how much to expose

Pin a version per team when the failure can stay within a team. Use a feature switch to bypass a risky path without reinstalling. The switch leaves completed writes intact. Before a format change, test the old reader on new records. If it fails, keep a compatible reader or prepare data recovery before allowing writes.

A release alarm trips at 2% failed imports. The stable group has two failures in 200 attempts. The candidate has two in 20. Combined, 4/220 is about 1.8%, so the alarm stays quiet. The candidate’s own failure rate is 10% against 1% in the control.

Pause expansion. Twenty attempts cannot establish the cause. Check the mix of users, inputs and versions. If both failures involve one file format, replay it on both builds before deciding whether to resume.

To make that decision during a live trial, agree in advance on the population, minimum exposure, delayed-error window, stop rule and rollback owner. Track latency and failure rate per version, including requests diverted to fallback. The [Google SRE Workbook on canary releases](https://sre.google/workbook/canarying-releases/) covers comparison design. The lab changes in-memory pins and routes no traffic.

### Can the old build read the queue?

In this example, v2 writes a list of reasons when an import fails. It can read both the list and the old text field. Version 1 accepts only text. After a failed canary, the owner disables list writes. Can the old build safely pick up delayed retries?

**Check the queue first.** Keep the compatible reader and pause affected retries. Verify new writes use text, then inspect the records already waiting, including delayed jobs.

- **Only text remains.** Replay a copy through v1 and check the displayed reason. If it matches, the format check clears rollback.
- **One list remains.** The flag leaves that record untouched. Keep the compatible reader until the worker drains the list safely or the data owner verifies a lossless conversion. Repeat the v1 check on the remaining queue and an ordinary text record.

## Recover after a timeout

In the [default release](../FIELD_GUIDE.md#from-approval-to-recovery), Blue installed v2 and rolled back to v1. Coral still uses v2. A late retry of Blue’s original request could undo that rollback.

**This command starts over.** It rebuilds the default history on every run. It cannot verify an earlier run where, for example, a 27,201-cent review bill left Coral on v1. If the job or versions differ, get the matching history before considering a retry.

```sh
python3 -ESB recovery.py
python3 -ESB -m unittest -v test_recovery
```

In [the recovery output](../recovery.py), compare `before`, both `manual` entries and `blind_retry`. Two lookups return `ALREADY_APPLIED`. Blue stays on v1 with one recorded v2 installation and one charge. A blind retry reinstalls v2, bringing both counts to two. Coral stays on v2 either way. These charge units are separate from pilot costs.

The release owner matches the original job, team, version and digest to the receiver record and ledger, then checks the linked rollback and peer pin. Missing or conflicting evidence means `HOLD`. A match confirms what happened to the original request. Any new action needs current authorization. If a timeout left the receiver unreachable, preserve the operation ID and escalate to its owner. Absence of a reply cannot establish non-delivery.

Close the incident with the affected scope, evidence of restoration, unresolved customer effects and a regression test. The lab simulates a withheld reply in memory. It cannot prove crash durability, authenticate a receiver or reverse an external action. [Record the decision](../FIELD_GUIDE.md#team-decision-record).
