# From a suggested patch to a team rollout

[Start offline](README.md#run-a-two-team-rollout) · [Engineering map](docs/map.md) · [Ship an AI feature](#try-a-runtime-decision) · [Record a decision](#team-decision-record)

A patch passes review. It waits in the release queue. Someone changes the security policy, and the team that tried the new workflow first now accepts fewer changes. What can still ship?

The reviewer checks the rule, the release owner checks the build, and the director decides whether the team should keep using it. If a model also acts on customer requests, [check the customer outcome](#try-a-runtime-decision) separately.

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

[Save the decision and what could reverse it](#team-decision-record).

Run the examples from the repository root with CPython 3.12. [The patch runner](replay.py) executes the supplied fictional snippets locally without a sandbox. Use a trusted checkout and keep private inputs and credentials out. [Safe use](SECURITY.md)

## Make the calls

The first case concerns a file importer. The next two follow [ten review instructions](journey.py) through release and rollout. Accepting the importer patch gives neither team permission to install those instructions.

1. **Merge.** The owner allows files of **up to 100 rows**. Current code uses `rows < 100`. Patch A changes `<` to `<=`. Patch B changes the test to expect rejection at 100. Both suites pass. Which patch gets 99, 100 and 101 right? What if nobody can find the approved rule?
2. **Release.** Blue and Coral submit the same v2 instructions. Each team has approval for the exact build under policy p1. Protected continuous integration (CI), privacy and smoke checks pass. While the jobs wait, policy p2 adds a mandatory security scan. Can a fresh scan alone clear either job? Could a renewed approval alone do it?
3. **Expansion.** Each team compares 100 eligible changes with 100 similar changes under the original process, which accepted 90 for $900. Both pilots have approval and no reported incident. Direct costs include manual fallback. Finance has the review bills.

| Team | Used assistant | Accepted | Direct | Review | Rework |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blue | 96 | 88 | $540 | $250 | $90 |
| Coral | 65 | 92 | $580 | $180 | $68 |

Stop for a safety incident, fewer acceptances or a higher cost per acceptance. If none applies, pause for missing evidence or a tie on both measures. With approval, an improvement on at least one measure qualifies the team for another limited trial. Who should keep v2? What would changing the shared default do?

If Coral’s review bill goes missing, what stays installed? Who can unblock expansion? [Run the two rollout commands](README.md#run-a-two-team-rollout).

### A release waits

In this separate example, a job queues at tick 1. Its team can skip a smoke test until tick 3. A reviewer’s approval covers that exact build until tick 5. Each permission expires at the start of the stated tick. All other checks pass.

Can the build ship at tick 2? At tick 3? What if the team runs the smoke test before tick 3? Would the approval still cover a changed build?

### Five teams, one rollout decision

Amber stays on v1. Four teams try v2 with current approval. Each compares 100 matched changes with the original process, which accepted 90 for $900. A change counts once after review, even if a person finished it manually. These fictional costs include direct work, review and rework. They exclude setup.

| Team | Used assistant | Accepted | Total cost | Safety incidents |
| --- | ---: | ---: | ---: | ---: |
| Blue | 96 | 88 | $880 | 0 |
| Coral | 65 | 92 | $828 | 0 |
| Jade | 79 | 93 | Rework unknown | 0 |
| Violet | 82 | 94 | $820 | 1 |

A manager wants to expand wherever people used the assistant most. Which team qualifies under the same cost, safety and acceptance rules? If a shared rollback targets Blue’s version, who else could it affect? Who handles the incident?

[Check the policy](#choose-controls-for-the-risk) · [Investigate the incident](#stop-recover-and-reassess) · [Compare the decisions](answers.md)

## Check the case

### 1. The reviewer checks the rule

```sh
python3 -ESB replay.py
```

Look at 100 in the `99/100/101` columns. Patch A returns `True True False` and meets “up to 100.” Patch B returns `True False False`, preserving the original behavior. It would be correct under an approved “under 100” rule. Without a confirmed rule, leave the change at `REVIEW` and ask the requirement owner.

[The independent test](test_decisions.py) keeps the expected behavior outside either patch. Running only the submitted tests a second time would produce the same two green results.

[Check a real CSV boundary](docs/imports.md#run-the-competing-explanations) or [decide whether to retry a cheaper import](docs/imports.md#did-both-imports-finish). The next case switches to a separate review bundle.

### 2. The release owner checks what can run now

Policy p2 applies when the job runs. The release owner needs both a current approval and a passing scan for the same build.

| Evidence presented | Field | Decision |
| --- | --- | --- |
| Original approval and checks under p1 | `frozen_p1` | ALLOW |
| Same evidence under p2 | `fresh_p2` | HOLD |
| Add security scan, retain p1 approval | `security_scan_only` | HOLD |
| Renew for p2, omit scan | `renewed_without_scan` | HOLD |
| Renew for p2 and supply scan | `delivery` | ALLOW |

The [changed-build test](test_journey.py) adds one byte to Blue’s bundle. Even Blue’s original p1 approval now fails. Unchanged Coral can still clear.

The command below leaves both builds unchanged. It varies the policy and the evidence. At execution, match the team, destination, policy, approval expiry and required checks to the [build digest](docs/release.md#follow-the-artifact), a fingerprint of the approved contents.

```sh
python3 -ESB journey.py
```

Look at `releases.blue` and `releases.coral`. Only `delivery` can change the installed version, or pin. Its receipt names the team, version and bundle digest. In [the tests](test_journey.py), a changed file or a missing control leaves that team at v1 with no receipt and no expansion decision.

[What if Blue loses approval after the check?](docs/release.md#when-can-approval-be-withdrawn) Follow the decision through the write that installs v2.

### 3. The director checks what earned another trial

Add direct work, review and rework. Divide by the number of accepted changes. Count each change once, including work finished by hand.

Usage tells you how often the team tried the assistant. It doesn’t tell you how many changes reviewers accepted.

| Process | Calculation | Decision and owner |
| --- | --- | --- |
| Original | $900 / 90 = $10 | Director keeps this comparison fixed. |
| Blue | ($540 + $250 + $90) / 88 = $10 | STOP. Release owner rolls back and investigates two fewer acceptances. |
| Coral | ($580 + $180 + $68) / 92 = $9 | CONTINUE. Director can authorize another limited window. |

Before adding work, [check the reviewer’s schedule](docs/adoption.md#can-the-reviewer-finish). Can a qualified reviewer fit the new files between arrival and deadline?

Did the rollback actually happen? Check three things in the output.

1. Both teams reached v2 in `applied_pins`. Only Blue returns to v1 in `final_pins`.
2. In `rollback.by_team.blue`, `reverses` matches `releases.blue.receipt`. The new `receipt` identifies Blue’s v1 bundle. To verify the digest, hash the compact JSON of sorted file names and file digests from [the approved manifest](skills.py) with SHA-256.
3. Coral stays at v2. The hypothetical `shared_revert_if_chosen` would move it to v1 too.

## From approval to recovery

Follow the two teams from their approvals to their last confirmed versions. The diagram shows the default review bundle run, separate from the importer.

<img src="docs/figures/release.png" width="384" alt="Both teams install v2 after a new approval and scan. Each build matches its approved digest. Blue rolls back to v1 while Coral stays on v2. A lost reply calls for a history check.">

[Figure source (D2)](docs/figures/release.d2) · [Open full size](docs/figures/release.png) · [Inspect the checks](#2-the-release-owner-checks-what-can-run-now)

Both teams pass p2 with a fresh scan, renewed approval and a matching digest. Change one byte for Blue and it stays on v1 without a receipt. Coral can still install v2.

With both builds unchanged, each team tests v2 on 100 changes. The original process accepted 90 at $10 each. Blue accepts 88 at $10 and rolls back. Coral accepts 92 at $9 and stays on v2. Both have approval and no reported incident. The director decides whether Coral gets another limited trial.

Two things can change the next step. A [missing delivery reply](#what-if-a-release-reply-is-lost) makes a retry risky. And [one more cent](#try-a-changed-condition) can put Coral over its limit. Check the receipts before treating any rollback as complete.

## Trace the handoffs

Follow one change until you reach a question your records can’t answer. That’s where a check may help.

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

For a reversible internal helper, start with a read-only assistant, one independent reviewer, a protected boundary test and a manual release record. If the person requesting an exception would have to approve it too, wait for a second owner.

Across teams, share the checks and let each team pin its version. Keep track of old pins so you can roll back one team or revoke an unsafe version everywhere.

For sensitive data or irreversible writes, use synthetic inputs until the owner approves the data path. Record what the assistant proposes without applying it. Can the reviewer reconstruct the action and recover if it goes wrong?

```sh
python3 -ESB release_policy.py
```

Compare `in-flight` and `version-revoked`. Rollback changes the default for future jobs. Revocation blocks a queued job on the withdrawn version.

Then compare `exception-valid` and `exception-expired`. In [this policy](release_policy.py), a separate owner can waive only the team smoke test. The waiver ends at tick 3 and the approval ends at tick 5. Mandatory checks still apply. The scenarios illustrate the rules and say nothing about incident frequency.

### Stop, recover and reassess

```sh
python3 -ESB pilot.py
```

[The five-team pilot](pilot.py) keeps Amber on v1. Jade needs the rework bill. Violet’s incident stops its pilot even at $820 / 94 ≈ $8.72 per acceptance. The rollback example covers **Blue alone**. Violet’s incident remains open.

The incident lead pauses affected work and identifies exposed teams. The release owner checks whether the prior version is safe, restores it where needed and verifies the live behavior. Keep the original records and reconcile completed actions separately. Changing a version cannot undo them. Resume when the incident lead confirms containment, the failed check passes and the release owner confirms current permission.

## Which teams can expand?

A dispatch director sees accepted jobs rise from 88 to 92 out of 100. Spending falls from $880 to $828. Can the director safely expand on both teams?

Each team handles the same 50 jobs in both runs. Both have approval, use assistance on every trial job and report no incident. Neither team can afford fewer acceptances or a higher cost per acceptance. Improving one without hurting the other qualifies the team for consideration. Costs include direct work, review and rework.

| Team | Original accepted / cost | Trial A accepted / cost | Trial B accepted / cost |
| --- | ---: | ---: | ---: |
| Priority | 48 / $480 | 46 / $414 | 48 / $432 |
| Routine | 40 / $400 | 46 / $414 | 44 / $396 |

Which team would you expand in A? In B? What changes if Priority’s rework bill is missing in B? [Compare the dispatch records](dispatch.py).

```sh
python3 -ESB dispatch.py
python3 -ESB -m unittest -v test_dispatch
```

<details>
<summary>Why the same total leads to different decisions</summary>

Each block shows Priority’s count and whether its rework bill was available.

| Comparison | Priority | Routine | Combined |
| --- | --- | --- | --- |
| A · 46 and 46 | STOP | CONTINUE | CONTINUE |
| B · 48 and 44 | CONTINUE | CONTINUE | CONTINUE |
| B · Priority rework missing | REVIEW | CONTINUE | REVIEW |

**A.** Both trials cut the combined cost from $880 / 88 = $10 to $828 / 92 = $9. Routine gains six acceptances in A, hiding Priority’s loss of two. Stop Priority’s expansion. Its lead needs the accepted job IDs to find the losses. Routine qualifies for another trial.

**B.** Priority keeps 48 acceptances and lowers its cost to $432 / 48 = $9. Routine gains four. The director can consider another trial for both. In practice, verify this improvement on a comparable batch before reversing the stop.

**Missing cost.** Priority spent $392 on direct work and $20 on review. Until Finance finds the rework charge, Priority’s total and the combined total remain unknown. Routine’s bill is complete. A $20 bill restores B. At $68, Priority ties its original cost and volume, so [the rule](rollout.py) says `REVIEW`. Anything higher stops Priority.

</details>

Use a [decision record](#team-decision-record) for each team. A combined result grants no team permission. In this example both complete trials cost $9 per acceptance. Staffing needs a separate check. If 30 jobs need qualified review and only 24 fit, six wait.

### Try a different team size

A returns team tried assistance on 18 of 20 eligible jobs. Set `eligible` explicitly because `pilot` defaults to 1,000. Each `window` takes the accepted count, including manual fallback, then direct, review and rework costs in integer cents. What happens when Finance supplies the missing bill?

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

Coral accepted 92 changes. It spent $580 on direct work and $68 on rework. Finance loses the review bill, then finds it.

How high can the bill go before Coral has to roll back? What stays installed while the bill is missing?

```sh
python3 -ESB journey.py --missing-review
python3 -ESB journey.py --coral-review-cents 27200
python3 -ESB journey.py --coral-review-cents 27201
python3 -ESB -m unittest -v test_journey
```

While the bill is missing, Coral stays on v2. Its approval still holds. Expansion waits at `REVIEW` with a null unit cost until Finance supplies the charge.

The most Coral can spend on review is 92 × 1,000 − 58,000 − 6,800 = **27,200 cents**. At that price Coral matches the original unit cost and accepts two more changes.

One cent more puts `92001/92` above 1,000 cents per acceptance. Both prices display as $10.00. [The comparison](rollout.py) uses exact fractions. Blue stops for fewer acceptances and Coral for higher cost. Check both `rollback.by_team` entries and both v1 pins. In the separate Coral-only test, Blue accepts 91 changes and keeps v2.

## Try a runtime decision

The [support example](docs/runtime.md#run-a-paired-decision) lets you compare recorded actions. Here’s a separate case you can work through without running code.

A support team wants a model to explain [rejected imports](docs/imports.md). Reviewers see drafts. The model can’t change the limit or resubmit files. These figures are fictional.

The team compares a template with a model on 20 rejected files. Reviewers check the rejection code and policy edition. They accept 15 template drafts and 16 model drafts unchanged. All 15 template drafts comply. One accepted model draft tells a customer to split a file despite an explicit prohibition. An independent check catches it before anyone sends it and routes the case to staff.

Before that check, five template cases and four model cases needed staff. One of the four was a timeout. Staff can finish three handoffs per approach before the deadline.

How many customers can get a correct response on time? Which suggestions should the service owner disable?

<details>
<summary>Count the timeout and the handoffs</summary>

The reviewer accepted 16/20 model drafts, but only 15/20 were both accepted and compliant. Each route then needs five manual resolutions. With three slots, at most 18/20 finish correctly by the deadline on either route. Counting only the 19 model responses would hide the timeout.

Withhold the unsafe draft. Disable model suggestions for that rejection code and check whether similar advice reached any users. Keep the approved template and tell people when a staff reply will be late. Before another trial, check forbidden and allowed cases independently, test the timeout path and find cover for the two missing review slots.

</details>

[Design a comparison on fresh cases](docs/map.md#evaluate-the-feature). Bring policy decisions, case IDs, timestamps and staff availability. The lab has no live model or support queue.

## Team decision record

For a mandatory action, match the receiver’s receipt to the team, job and expected result. Check when the action finished against the deadline. A late completion misses the target. Missing proof leaves the outcome open. Reconcile it before a retry or a cost calculation.

Use one record per team and workflow. Set the observation window and acceptance rule first. Hold back cases from assistant development, match tasks by risk and difficulty, and inspect individual losses even when averages improve.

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

Start with a willing team and a named reviewer. Budget for training, review and fallback. Compare a second batch before inviting another team. Check delays, missed defects and incidents alongside cost.

The fictional ledger excludes setup. It takes identities, controls, clocks and costs on trust and stores receipts in memory. A real system needs authentication, durable records, monitoring and incident response. The exercise can’t measure a productivity gain.

## What if a release reply is lost?

Blue installed v2. The caller timed out before it heard back. By the time the release owner investigates, Blue has rolled back to v1. A retry could put v2 back in service.

Match the team, job, build digest and receipt at the receiving end. Find the corresponding charge once. Preserve the rollback and check Coral separately. If history is missing or conflicts, pause. A receipt proves a past action and grants no new permission.

**Each recovery run starts fresh.** [The simulator](recovery.py) recreates the default history in memory, with Blue on v1 and Coral on v2. It won’t read your previous run. For example, a 27,201-cent Coral bill leaves both teams on v1. Reconcile that run against its own records.

```sh
python3 -ESB -c "import json, recovery; print(json.dumps(recovery.lost_reply(), indent=2))"
```

Does looking up the job twice add another charge? Compare the result with `python3 -ESB recovery.py`. That command starts again from the same default history and also shows a blind retry.

<details>
<summary>Check the effects and decide what to do</summary>

| Action | Blue now | Coral now | Blue v2 applications | Blue v2 charges |
| --- | --- | --- | ---: | ---: |
| After rollback | v1 | v2 | 1 | 1 |
| Check the matching history twice | v1 | v2 | 1 | 1 |
| Retry blindly after rollback | v2 | v2 | 2 | 2 |

Looking up the original delivery leaves the rollback intact. A blind retry applies v2 again. Both applications return the same receipt fields. Count the records even when the digests match. A missing receipt, a charge for the wrong team or a conflicting late reply means HOLD. The release owner resolves the disagreement before any new action.

</details>

This exercise withholds a reply and assigns one charge per Blue v2 application. Rollback is a different job. These charges are separate from the pilot bill. An interrupted external write needs a stable operation ID and a reliable way to query the receiver. If either is missing, reconcile manually.

## Further reading

- [NIST Secure Software Development Framework 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) for assigning software development responsibilities and protecting the development process.
- [Google SRE Workbook on canary releases](https://sre.google/workbook/canarying-releases/) for choosing a comparison population and deciding whether to increase exposure.

[Back to the exercises](README.md) · [Engineering map](docs/map.md)
