# From reviewed revision to recoverable release

[Engineering map](map.md) · [Review a change](development.md) · [Decide on expansion](adoption.md)

A build can pass review, wait in a queue and lose permission before it runs. A release can also succeed while its caller sees a timeout. Before starting, check whether this team can still release this build. Before retrying, check the destination for a record of what already happened.

## Follow the artifact

Suppose revision A passed review. Revision B changes the packaging script but leaves the main source file untouched. Even with the same file digest and a passing check for A, you still cannot tell which package B produced. Follow the package from the reviewed inputs to the exact bytes the destination will receive.

| Handoff | Evidence to keep | Stop or recover |
| --- | --- | --- |
| Source to CI | Repository, full revision, reviewed workflow and dependency lock changes | An unexpected install hook appears. Inspect its source in isolation before granting build access. |
| CI to builder | Protected test results for that revision, build definition and authorized builder | A check belongs to A. Rerun protected checks for B even if one file is identical. |
| Builder to registry | Artifact digest, provenance and resolved inputs | The subject digest differs from the package. Quarantine it and rebuild from the reviewed inputs. |
| Registry to destination | Verified artifact, destination, policy revision, approvals and expiry | A tag moved or approval lapsed. Resolve the digest again and obtain current authority. |
| Destination to operator | Operation ID, receiver receipt, active version and charge | A reply went missing. Look up the original operation before deciding what happened. |

Use [SLSA v1.1 provenance](https://slsa.dev/spec/v1.1/provenance) to distinguish the artifact named in the statement’s subject from the build definition and the builder in the run details. Check the statement’s authenticity against a trusted issuer and expected builder, then compare the subject digest with the bytes to promote. Inspect the declared source and build parameters against policy. A plausible unsigned JSON file can describe any build. Valid provenance alone cannot show that the business rule is correct.

For a small internal release, a protected CI build and a human comparing the reviewed digest at promotion may suffice. Across many repositories, automate the same verification when manual checks become inconsistent. Reusing the verified artifact avoids a second build with different inputs. If an environment needs a rebuild, treat its output as a new artifact with its own evidence.

## Keep untrusted checks separate from deployment

Inspect [the included workflow](../.github/workflows/checks.yml). It grants read access to repository contents, pins the checkout action by commit and runs the exercises. It has no deploy step. In your own workflow, keep unreviewed code away from privileged credentials and runners. Pass untrusted fields as data instead of composing shell programs from issue text. Review workflow changes as carefully as application changes. See [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).

The following local commands use fictional evidence. They invoke no hosted CI, security scanner or registry.

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py
python3 -ESB -m unittest -v test_journey test_skills
```

In [the journey](../journey.py), both teams submit the same v2 bundle. The p1 check allows it. Under p2, inspect `security_scan_only` and `renewed_without_scan`. Each holds. The release needs both a current approval for that team and a security scan. Exchanging approvals across teams fails even with identical bytes. A held team gets no release receipt. The exercise trusts the supplied scan result and identities.

## When can approval be withdrawn?

Keep Blue’s v2 files and passing scan fixed. If the reviewer withdraws approval before the final p2 check, Blue stays on v1. What happens if the reviewer withdraws it just after `ALLOW`?

In this simulation, [`journey.release`](../journey.py) checks a snapshot. [`skills.deploy`](../skills.py) then checks the team, version and file manifest. It never consults the reviewer again. Blue moves to v2 just as it would with approval intact, even though a fresh policy check would now hold the release. Coral’s version stays unchanged.

If withdrawal must stop every pending installation, the receiver needs to check the current grant for that team, policy and build in the same transaction that changes the installed version. Make withdrawals use the same ordering. If withdrawal commits first, refuse the write. If installation commits first, preserve the receipt and assess rollback. The lab has no live approval service.

## Choose how much to expose

Use a team pin when failures can be contained within a team. Use a feature switch when the risky path can be bypassed without changing the installed package. A switch cannot reverse a completed write. For a database format change, first verify that the previous reader can consume records written by the new version. If it cannot, keep compatible reads during the transition or plan a separate data recovery before allowing writes.

**Canary exercise on paper.** A stable group records 2 failed imports in 200 attempts. A candidate group records 2 in 20. The combined rate is 4/220, about 1.8%, below a fictional 2% alert. The candidate alone is at 10% versus 1% in the control. Pause widening exposure and compare failing inputs, versions and cohort mix. Twenty attempts cannot establish causality. If both failures involve one unsupported file format, replay that format on both versions. Resume only after the agreed cohort limits and observation window are satisfied.

To make that decision during a live trial, agree in advance on the population, minimum exposure, delayed-error window, stop rule and rollback owner. Track latency and failure rate per version, including requests diverted to fallback. The [Google SRE Workbook on canary releases](https://sre.google/workbook/canarying-releases/) covers comparison design. The lab changes in-memory pins and routes no traffic.

### Can the old build read the queue?

In this paper exercise, a feature flag lets v2 save an import failure as a list of reasons. The v2 reader handles both lists and the old single text field. The v1 reader expects text. After a canary fails, the release owner switches off list writes. Nobody knows yet what reached the retry queue. Is it safe to reinstall v1?

**Unknown.** Keep the compatible v2 reader and pause affected retries. Verify that new writes use text. Before rolling back, inspect the saved records the old worker would receive, including delayed retries.

- **Only text remains.** Replay a copy through v1 and check the displayed reason. If it matches, the format check clears rollback.
- **One list remains.** The flag leaves that record untouched. Keep the compatible reader until the worker drains the list safely or the data owner verifies a lossless conversion. Repeat the v1 check on the remaining queue and an ordinary text record.

## Recover after a timeout

[Trace the default release](../FIELD_GUIDE.md#from-approval-to-recovery). Blue applied v2 and later rolled back to v1. Coral still uses v2. Predict what happens if the caller resends Blue’s original request.

**Fresh simulation.** The command below builds that default history each time. It cannot check an earlier run. For example, a 27,201-cent Coral review bill leaves Coral on v1. If the job or versions differ, stop and check the matching history before considering any retry.

```sh
python3 -ESB recovery.py
python3 -ESB -m unittest -v test_recovery
```

Compare `before`, both `manual` entries and `blind_retry` in [the output producer](../recovery.py). Two lookups return `ALREADY_APPLIED`. Blue keeps the rollback, with one recorded application of v2 and one charge. A blind retry installs v2 again and brings both counts to two. Coral remains at v2 in both paths. These charge units are separate from pilot costs.

The release owner matches the original job, team, version and digest to the receiver record and ledger, then checks the linked rollback and peer pin. Missing or conflicting evidence means `HOLD`. A match confirms what happened to the original request. Any new action needs current authorization. If a timeout left the receiver unreachable, preserve the operation ID and escalate to its owner. Absence of a reply cannot establish non-delivery.

Close the incident with the affected scope, evidence of restoration, unresolved customer effects and a regression test. The lab simulates a withheld reply in memory. It cannot prove crash durability, authenticate a receiver or reverse an external action. [Record the decision](../FIELD_GUIDE.md#team-decision-record).
