# From a suggested patch to a team rollout

[Start offline](README.md#run-a-two-team-rollout) · [Engineering map](docs/map.md) · [Ship an AI feature](#try-a-runtime-decision) · [Record a decision](#team-decision-record)

**Building with AI.** This guide follows the decisions a reviewer, a release owner and an engineering director make when a team uses AI to develop software. Each needs different evidence. A patch can meet the approved rule while the build still lacks permission to ship. Even after a successful release, the team’s results may justify a rollback.

If a model also affects customers during operation, the runtime exercise looks at what happens to their requests, including those that need a person’s help.

| What do you need to decide? | Start here | Evidence to bring |
| --- | --- | --- |
| Should a model be in the product at all? | [Compare a rule, a draft and an action](docs/map.md#choose-an-architecture) | Current outcome, cost of a mistake and fallback |
| Did the model improve while users got worse results? | [Try a runtime decision](#try-a-runtime-decision) | Paired cases, handoffs and completed outcomes |
| Both patches pass their tests. Which meets the rule? | [Make the calls](#make-the-calls), then [check the case](#check-the-case) | One boundary input and the approved rule |
| The tests pass and the bill fell. Did both jobs finish? | [Inspect three captures before checking](docs/imports.md#did-both-imports-finish) | Required receipt fields and an unaffected batch |
| What can an assistant change? | [Trace the handoffs](#trace-the-handoffs) and [choose controls](#choose-controls-for-the-risk) | Permitted files, tools and independent review |
| Can a queued build run now? | [Recheck the release](#2-the-release-owner-checks-what-can-run-now) | Current approval and scan for these bytes |
| Can we reverse one team’s release? | [Compare installed versions](#3-the-director-checks-what-earned-another-trial) or [reconcile a lost reply](#what-if-a-release-reply-is-lost) | Original receipt, rollback and peer version |
| Which teams can expand? | [Split a pooled result](#which-teams-can-expand) or [change a review bill](#try-a-changed-condition) | Matched acceptances and complete costs per team |

Record your call and what would reverse it in the [team decision record](#team-decision-record).

Use CPython 3.12 from the repository root. The lab runs offline. [The patch exercise](replay.py) executes the included fictional snippets in local subprocesses. It provides no sandbox. Keep untrusted code, private records and credentials out of the lab. See [safe use](SECURITY.md).

## Make the calls

Case 1 concerns a file importer. Cases 2 and 3 concern [a separate bundle of ten review instructions](journey.py). Passing the importer tests or approving its patch gives neither team permission to install those instructions.

Before running the commands, write down a merge decision, a release decision and a decision for each team. For every hold, name who can clear it and what evidence would change the call.

1. An approved requirement permits files of **up to 100 rows**. Current code uses `rows < 100`. Patch A changes the operator to `<=`. Patch B changes the test to expect rejection at 100. Both proposed suites pass. Predict behavior at 99, 100 and 101. What if the owner cannot find the approved requirement?
2. Blue and Coral submit the same version 2 review instructions under policy p1. Both have a reviewer’s approval for the exact build. Both passed protected continuous integration (CI) checks, privacy checks and basic smoke tests. Before execution, p2 adds a mandatory security scan. Can a fresh scan alone clear either job? Can a renewed approval alone do it?
3. Each team compares 100 eligible changes with 100 comparable changes handled under the original process. The original process accepted 90 and cost $900. Both pilots have approval and no reported incident. Direct costs include manual fallback. Review and rework are separate. Finance keeps the review bills for both teams.

| Team | Used assistant | Accepted | Direct | Review | Rework |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blue | 96 | 88 | $540 | $250 | $90 |
| Coral | 65 | 92 | $580 | $180 | $68 |

Compare the number of accepted changes and the cost per acceptance. Stop for a safety incident or if either measure gets worse. If there is no reason to stop but evidence is missing or both measures stay the same, pause expansion for review. With approval, continue a limited trial if at least one measure improves and neither worsens. Which team should keep v2? What would reverting a shared default change?

What if Coral’s review bill is missing? Predict what stays installed and who can unblock the next trial. Then [return to the two rollout commands](README.md#run-a-two-team-rollout).

### A release waits

In a separate timing exercise, a reviewer approves a specific build until tick 5. The team has permission to skip a smoke test until tick 3. Expiry is exclusive. The queue receives the job at tick 1. All other checks pass.

Can it ship at tick 2? At tick 3? What if the team runs the smoke test before tick 3 and the build is unchanged? Try a different build under the original approval.

### Five teams, one rollout decision

Amber stays on version 1. Four other teams try version 2 of the review instructions. All four pilots have current approval. For each pilot, compare 100 matched changes under two processes. The original process accepted 90 at a total cost of $900. A change counts once after review. The assisted process includes manual fallback. Costs cover all direct work, review and rework. Setup is excluded. These figures are fictional inputs.

| Team | Used assistant | Accepted | Total cost | Safety incidents |
| --- | ---: | ---: | ---: | ---: |
| Blue | 96 | 88 | $880 | 0 |
| Coral | 65 | 92 | $828 | 0 |
| Jade | 79 | 93 | Rework unknown | 0 |
| Violet | 82 | 94 | $820 | 1 |

A manager wants to expand the pilot for the team that used the assistant most. For each team, check approval and flag missing inputs for review. A safety incident, fewer acceptances or a higher unit cost stops the pilot. An approved pilot with complete evidence and no incident can continue if at least one measure improves and neither worsens. Which team earns another trial? If Blue alone rolls back, which other teams change under a shared default? Who acts on the incident before work resumes?

Write down one decision per team. Compare your answers with [the release and pilot key](answers.md) after the [policy check](#choose-controls-for-the-risk) and [incident exercise](#stop-recover-and-reassess).

## Check the case

### 1. The reviewer checks the rule

```sh
python3 -ESB replay.py
```

Read the `99/100/101` columns. A gives `True True False`. B gives `True False False`, exactly the original behavior. A matches the inclusive rule. An approved **under 100** rule would select B. Missing authority produces `REVIEW`. The requirement owner resolves it before merge.

The decisive observation is one input, 100. [The independent expectations](test_decisions.py) live outside both proposed changes. A second reviewer running only the proposed tests would see two green results.

**Follow the importer further.** [Check a real CSV boundary](docs/imports.md#run-the-competing-explanations), then [decide whether to retry a cheaper import](docs/imports.md#did-both-imports-finish). The next exercise switches to a separate review bundle.

### 2. The release owner checks what can run now

The reviewer approved the build under p1. While it waited in the queue, p2 added a mandatory security scan. The release owner now needs both a current approval and a passing scan for the same build.

| Evidence presented | Field | Decision |
| --- | --- | --- |
| Original approval and checks under p1 | `frozen_p1` | ALLOW |
| Same evidence under p2 | `fresh_p2` | HOLD |
| Add security scan, retain p1 approval | `security_scan_only` | HOLD |
| Renew for p2, omit scan | `renewed_without_scan` | HOLD |
| Renew for p2 and supply scan | `delivery` | ALLOW |

The [changed-build test](test_journey.py) adds one byte to Blue’s bundle. Even Blue’s original p1 approval now fails. Unchanged Coral can still clear.

The command below keeps both builds unchanged and varies the policy and evidence. At execution, check the team, destination, policy, approval expiry and required controls against the [artifact digest](docs/release.md#follow-the-artifact), a fingerprint of the approved contents.

```sh
python3 -ESB journey.py
```

Compare `releases.blue` and `releases.coral` in the JSON. Only the final delivery check can change the installed version (the pin). When it succeeds, the receipt identifies the team, version and digest of the bundle that ran. A changed file or a missing required control leaves the affected team at v1 with no receipt and no expansion assessment. [The journey tests](test_journey.py) exercise both failures.

[What if Blue loses approval after the check?](docs/release.md#when-can-approval-be-withdrawn) Follow the decision through the write that installs v2.

### 3. The director checks what earned another trial

Once a team has installed the bundle, the director needs to know what it cost to get a change accepted. Add direct, review and rework costs **together**, then divide by the number of accepted changes. Count each acceptance once, even if someone had to finish the work manually.

Usage answers a separate question. Of the 100 eligible changes, how many involved the assistant?

| Process | Calculation | Decision and owner |
| --- | --- | --- |
| Original | $900 / 90 = $10 | Director keeps this comparison fixed. |
| Blue | ($540 + $250 + $90) / 88 = $10 | STOP. Release owner rolls back and investigates two fewer acceptances. |
| Coral | ($580 + $180 + $68) / 92 = $9 | CONTINUE. Director can authorize another limited window. |

Blue accepted two fewer changes at the same unit cost, so the release owner rolls Blue back. Coral accepted two more at a lower unit cost and qualifies for another limited trial.

Before adding work, [check the reviewer’s schedule](docs/adoption.md#can-the-reviewer-finish). Can a qualified reviewer finish the new files between arrival and deadline while keeping existing commitments?

To verify the rollback, compare `applied_pins` with `final_pins`. Both teams reached v2. In `rollback.by_team.blue`, compare `reverses` with `releases.blue.receipt`. The new `receipt` identifies Blue’s v1 bundle. Check its digest against the SHA-256 of the compact JSON encoding of the sorted file names and file digests in [the approved manifest](skills.py). Coral stays at v2. The hypothetical `shared_revert_if_chosen` would also move Coral to v1.

## From approval to recovery

**An approved release can still need a rollback for one team.** Read down from the two approvals to the last confirmed version for each team. This is the default simulation of a review bundle. The importer patch is a separate exercise.

<img src="docs/figures/release.png" width="384" alt="Both teams install v2 after a new approval and scan. Each build matches its approved digest. Blue rolls back to v1 while Coral stays on v2. A lost reply calls for a history check.">

[Figure source (D2)](docs/figures/release.d2) · [Open full size](docs/figures/release.png) · [Inspect the checks](#2-the-release-owner-checks-what-can-run-now)

Under p2, each team needs a security scan and renewed approval. The build must still match the approved digest. Change one byte in Blue’s bundle and Blue stays on v1 without a receipt. Coral can still install v2.

With both builds unchanged, each team tests v2 on 100 changes. The baseline accepts 90 at $10 each. Blue accepts 88 at $10 each. Coral accepts 92 at $9 each. Both have current approval and no reported incident. Confirm Blue’s rollback to v1 and Coral’s unchanged v2. Only the director can authorize another limited trial for Coral. In the [lost-reply exercise](#what-if-a-release-reply-is-lost), Blue’s matching receipt, charge and rollback establish what happened. Replaying the job would undo the rollback.

**Change one fact.** What if Coral’s review cost rises by one cent above its [break-even charge](#try-a-changed-condition)? Predict both versions first. Inspect the rollback receipts before treating a STOP decision as a completed rollback.

## Trace the handoffs

To decide where to add a control, follow a change through your own records. Find the first decision you cannot support with evidence. The last column suggests what to check there.

| Decision and owner | Input → retained evidence | Symptom → check and response |
| --- | --- | --- |
| Start a pilot · engineering director | One reversible workflow, comparable historical cases, staffed review and fallback → eligibility rule and stop criteria | No one can undo a change → rehearse restoration first or restrict work to suggestions. |
| Define behavior · requirement owner | Approved rule and edition → examples on either side of the boundary | Two green patches disagree → check the disputed input against the original rule. Pause if the rule changed. |
| Supply context · engineer | Allowed files, dependency versions and tool permissions → small task brief and proposed diff | Suggestion assumes an obsolete interface → inspect the checked-out signature. Remove unnecessary write access and retry with the right version. |
| Merge · independent reviewer | Diff, changed tests and protected expectations → decision tied to the reviewed revision | Tests changed with code → run the independent example against old and new implementations. Reject unexplained differences. |
| Release · platform owner | Trusted CI results, destination, artifact digest and live approval → execution decision and receipt | Job waited or bytes changed → compare digest and recheck actor, team, repository, policy and expiry at execution. Hold until the missing owner or check responds. |
| Expand · director and finance | Matched outcomes, incidents and itemized costs → decision per team | Usage rose while throughput fell → recount unique acceptances, including fallback. Reconcile missing charges before expanding. |
| Recover · incident lead | Affected versions, receipts and last approved target → containment record and verified pins | A peer changed during rollback → compare every team’s before and after pins. Stop wider rollout and restore the affected scope. |

### Choose controls for the risk

A small team changing a reversible internal helper can start with a read-only assistant, one independent reviewer, a protected boundary test and a manual release record. If one person must author and approve an exception, keep the change pending until an independent owner is available.

For many teams, keep enterprise checks common and give each team a version pin. This makes selective rollback possible and creates a duty to inventory old pins. Use a central revocation when a shared version is unsafe. A local pin cannot make that version safe.

For sensitive data or irreversible writes, keep the assistant on synthetic inputs until the owner approves the data path and a human can review the proposed action. Start with a shadow comparison that records proposed changes without applying them. Automated execution adds little when a reviewer cannot reconstruct the change or recover from it.

```sh
python3 -ESB release_policy.py
```

Compare `in-flight` with `version-revoked`. An ordinary rollback changes future defaults. Revocation blocks the queued version. Compare `exception-valid` with `exception-expired`. In [the policy exercise](release_policy.py), the separate policy owner can waive only the team smoke test. An exception expiring at tick 3 is unusable at 3. The reviewer’s approval expires at 5. Neither overrides mandatory controls. These cases are constructed examples, so their frequencies tell you nothing about incident rates.

### Stop, recover and reassess

```sh
python3 -ESB pilot.py
```

[The wider pilot](pilot.py) includes Amber pinned to v1 and four v2 teams. Jade needs rework costs before a decision. Violet’s incident stops its pilot despite $820 / 94 ≈ $8.72 per acceptance. The printed rollback comparison independently rehearses **Blue alone**. It does not resolve Violet’s incident.

In a real incident, the incident lead pauses affected work, preserves the original evidence and identifies exposed teams. The release owner checks whether the previous version is safe, restores the approved scope and verifies the live version and affected behavior. Reconcile any already completed actions separately. Changing a pin cannot undo them. Resume only after the incident owner records containment, the failed check passes and the release owner confirms current authority.

## Which teams can expand?

A dispatch director sees accepted jobs rise from 88 to 92 out of 100. Total cost falls from $880 to $828. **Before reading the split, write down what the director can conclude about each team.**

Each team handles the same 50 eligible jobs in both arms. Both have approval, use assistance on all trial jobs and report no incidents. Each must preserve its own accepted count without raising cost per acceptance. An improvement on either measure earns consideration for another trial. Costs include direct work, review and rework.

| Team | Original accepted / cost | Trial A accepted / cost | Trial B accepted / cost |
| --- | ---: | ---: | ---: |
| Priority | 48 / $480 | 46 / $414 | 48 / $432 |
| Routine | 40 / $400 | 46 / $414 | 44 / $396 |

Decide separately for each team and for the combined window. What changes if Priority’s rework bill is missing in B? Name the record you would recover and the person who could clear the decision. Write your predictions before running [the dispatch exercise](dispatch.py).

```sh
python3 -ESB dispatch.py
python3 -ESB -m unittest -v test_dispatch
```

<details>
<summary>Check the three comparisons and decide what would reverse each call</summary>

Read the three output blocks in order. The first line of each names Priority’s trial count and whether its rework cost was observed.

| Comparison | Priority | Routine | Combined |
| --- | --- | --- | --- |
| A · 46 and 46 | STOP | CONTINUE | CONTINUE |
| B · 48 and 44 | CONTINUE | CONTINUE | CONTINUE |
| B · Priority rework missing | REVIEW | CONTINUE | REVIEW |

**A.** Both complete trials improve the pooled figure from $880 / 88 = $10 to $828 / 92 = $9. Routine gains six acceptances in A, concealing Priority’s loss of two. Stop Priority expansion. Ask its lead to compare accepted job IDs and inspect the lost work. Counts alone cannot identify the jobs or explain the drop. Routine qualifies for another monitored window.

**B.** Keep the same pooled totals and change the mix of accepted jobs. Priority now meets its floor of 48 at $432 / 48 = $9. Routine accepts four more than before. The director can consider another trial for both. In a real review, require a comparable observed window before reversing the stop.

**Missing cost.** Priority’s recorded direct cost is $392 and review costs $20. Finance must recover the rework charge. Until then both Priority and Combined have unknown total and unit cost. Routine’s record is complete. Restoring the $20 bill reproduces B. A bill of $68 would tie Priority’s original cost and volume, leaving it at REVIEW. Anything higher stops Priority under [the same decision rule](rollout.py).

</details>

Use one [decision record](#team-decision-record) per team. Combined is a cross-check on the two windows. It grants no team permission. The exercise fixes complete trial costs at $9 per acceptance and supplies fictional outcomes. Check capacity separately before expanding. If 30 jobs need qualified review and only 24 fit the window, six must wait. The script does not measure that queue.

### Try a different team size

A returns team has 20 eligible jobs. It used assistance on 18. Count all accepted jobs in each matched window, including manual fallback. Set `eligible` explicitly because `pilot` defaults to 1,000. Each `window` takes the accepted count followed by direct, review and rework costs in integer cents. Predict the decision before and after Finance supplies the missing bill.

```sh
python3 -ESB - <<'PY'
from rollout import decide, pilot, window

row = pilot("Returns", "Triage", used=18, approved=True,
            baseline=window(16, 13000, 2000, 1000),
            ai=window(17, 12300, 2000, None))
row["eligible"] = 20
for bill in (None, 1000):
    row["ai"]["rework_cents"] = bill
    result = decide(row)
    print(result["decision"], result["ai"]["cents_per_accepted"])
PY
```

With the bill missing, expect `REVIEW None`. With $10 of rework, expect `CONTINUE 900`. The cost per acceptance fell from $160 / 16 to $153 / 17. The team can consider another trial.

For a decision that also depends on individual jobs, [compare a third team with its staff takeover deadline](docs/adoption.md#check-a-third-team).

## Try a changed condition

Coral accepted 92 changes and spent $580 on direct work and $68 on rework. Finance first loses the review bill, then recovers it. Only the review charge varies.

**Before running anything**, write down the largest review bill in cents that would still let Coral continue. What happens if the bill is one cent higher? Predict both teams’ final versions and name the person who can resolve a missing bill.

```sh
python3 -ESB journey.py --missing-review
python3 -ESB journey.py --coral-review-cents 27200
python3 -ESB journey.py --coral-review-cents 27201
python3 -ESB -m unittest -v test_journey
```

A missing bill produces `REVIEW` and a null unit cost. Finance supplies the missing cost. Coral stays pinned at v2 while expansion waits. The release approval remains intact.

The ceiling is 92 × 1,000 − 58,000 − 6,800 = **27,200 cents**. At the ceiling Coral matches baseline unit cost and accepts two more changes. One cent higher, `92001/92` exceeds 1,000 cents even though both display as $10.00 to two decimals. [The decision rule](rollout.py) compares exact fractions. Both teams now stop for different reasons. Check both entries in `rollback.by_team` and both v1 pins. The Coral-only test raises Blue’s acceptances to 91 and shows Blue retaining v2.

## Try a runtime decision

For a runnable check on a separate support example, [compare recorded actions](docs/runtime.md#run-a-paired-decision). For the underlying importer, [test the header boundary](docs/imports.md).

**Shipping AI · paper exercise.** The importer still enforces the approved row limit in code. The support team wants a model to draft explanations for rejected files. It may show a suggestion to a reviewer. It cannot change the limit or resubmit a file. The following numbers are fictional and independent of the Python exercises.

Compare a template with a model on the same 20 rejected files. Reviewers check the explanation against the rejection code and policy edition. They accept 15 template drafts and 16 model drafts unchanged. All 15 accepted template drafts comply. One of the 16 accepted model drafts tells a customer to split a file despite an explicit prohibition. An independent check catches that advice before anyone sends it and routes the case to staff.

Before that check, the template had sent five cases to staff and the model had sent four, including one timeout. Staff can finish three handoffs per arm before the deadline.

**Decide before opening the answer.** How many drafts pass independent inspection? Can the queue clear in time? What should the service owner disable, and which observation would justify a new trial?

<details>
<summary>Check the denominator and the fallback</summary>

The reviewer accepted 16/20 model drafts, but only 15/20 were both accepted and compliant. Each route then needs five manual resolutions. With three slots, at most 18/20 finish correctly by the deadline on either route. Counting only the 19 model responses would hide the timeout.

The service owner should withhold the unsafe draft, disable model suggestions for that rejection code and check whether any similar message reached a user. Keep the approved template and route unresolved cases to staff with an explicit delay. Before another trial, test the prohibition and nearby allowed cases independently, verify the timeout path and show that qualified staff can clear the expected handoffs. A safer draft alone cannot supply two missing review slots.

</details>

Use the [runtime evaluation route](docs/map.md#evaluate-the-feature) to design a held-out comparison. The team supplies policy decisions, case IDs, timestamps and review capacity. The lab has no live model or support queue.

## Team decision record

When a required action has a deadline, match its receiver receipt to the team, job and expected result before counting it. Compare the recorded completion time with the deadline. A late completion misses the target. Missing proof leaves the outcome open. Reconcile before retrying or dividing cost by completed work.

Copy one record per team and workflow. Set the observation window and acceptance rule before seeing results. Keep a separate set of cases outside assistant development. Compare similar risk and complexity, record exclusions, and inspect individual regressions even if averages improve.

```text
Team / workflow / window / accountable director:
AI used in development, at runtime or both / simplest alternative:
Eligible work and exclusions / risk / fallback owner:
Approved requirement, edition and owner / disputed boundary:
Permitted context and tools / proposed change / changed tests:
Independent expected and observed behavior / reviewer / merge call:
Repository, revision, build digest / CI evidence / current policy:
Approval owner and expiry / exception scope, owner and expiry:
Execution decision / receipt / prior and current team pins:
Required effect / observed owner and job / evidence gap / safe lookup:
Unaffected control / what must stay unchanged after recovery:
Required action / job / deadline / receipt / completion time / verified outcome:
Original and assisted windows, each with eligible, accepted and incidents:
Direct + review + rework / accepted for each window / missing costs:
Decision and reason / next owner / observation that would reverse it:
For runtime AI, model and prompt versions / evaluation set / failed cases:
Timeout and refusal behavior / manual capacity / stop threshold and owner:
Rollback target and receipt / peer pins checked / resume authority:
```

For adoption, start with one willing team and a named reviewer. Budget time for review, training and fallback. Repeat on a comparable window before inviting another team. Check queue delay, escaped defects and incident severity alongside cost. The fictional ledger excludes setup and supplies no causal productivity evidence. The lab trusts identities, controls, clocks and costs. Its receipts are in-memory records. Authentication, durable audit, monitoring, real deployment and incident response remain the reader’s responsibility.

## What if a release reply is lost?

Blue applied v2, but the caller timed out waiting for the reply. By the time the release owner investigates the timeout, Blue has rolled back to v1. Retrying the original request could put v2 back into service.

Check the original team, job, build digest and receiver receipt before any resend. Match the attempt to the cost ledger once. Preserve the later rollback and verify Coral’s version separately. If history is missing or disagrees, hold for reconciliation. A historical receipt can confirm a past action. It cannot grant current permission.

**Start a fresh case.** [The recovery exercise](recovery.py) rebuilds the default history in memory on every run. It reads no earlier result. Blue is on v1 and Coral on v2. A run with a 27,201-cent Coral review bill ends with both on v1. If your job, receipt or versions differ, stop and reconcile that run’s own records.

```sh
python3 -ESB -c "import json, recovery; print(json.dumps(recovery.lost_reply(), indent=2))"
```

Predict Blue’s current version, the number of times Blue received v2 and the number of charges after two lookups. Run `python3 -ESB recovery.py` to compare a single blind retry from the same starting state.

<details>
<summary>Check the effects and decide what to do</summary>

| Action | Blue now | Coral now | Blue v2 applications | Blue v2 charges |
| --- | --- | --- | ---: | ---: |
| After rollback | v1 | v2 | 1 | 1 |
| Check the matching history twice | v1 | v2 | 1 | 1 |
| Retry blindly after rollback | v2 | v2 | 2 | 2 |

The manual check confirms the earlier delivery and leaves the rollback in force. The retry actually reapplies v2 in the simulation. Both applications return the same receipt fields. Compare the records and their counts before trusting a matching digest. A missing receipt, a charge for the wrong team or a conflicting late reply means HOLD. The release owner must resolve the disagreement before considering any new action.

</details>

This exercise withholds the reply and supplies a synthetic job ID and one charge per Blue v2 application. Rollback is a separate job. These charges are independent of the pilot costs. The lab keeps its records in memory and cannot recover an interrupted external write. A durable implementation needs a stable operation identifier and an authoritative receiver lookup. Start with manual reconciliation when the receiver cannot guarantee either.

## Further reading

- [NIST Secure Software Development Framework 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) for assigning software development responsibilities and protecting the development process.
- [Google SRE Workbook on canary releases](https://sre.google/workbook/canarying-releases/) for choosing a comparison population and deciding whether to increase exposure.

[Back to the exercises](README.md) · [Engineering map](docs/map.md)
