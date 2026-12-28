# From a suggested patch to a team rollout

A reviewer can approve a patch while the release owner holds the build. A team can ship a valid build and still decide to stop its pilot. This guide follows those decisions and the evidence each person needs.

| What do you need to decide? | Start here | Evidence to bring |
| --- | --- | --- |
| Which green patch meets the rule? | [Make the calls](#make-the-calls), then [check the case](#check-the-case) | One boundary input and the approved rule |
| What can an assistant change? | [Trace the handoffs](#trace-the-handoffs) and [choose controls](#choose-controls-for-the-risk) | Permitted files, tools and independent review |
| Can a queued build run now? | [Recheck the release](#2-the-release-owner-checks-what-can-run-now) | Current approval and scan for these bytes |
| Can we reverse one team’s release? | [Compare pins](#3-the-director-checks-what-earned-another-trial) or [reconcile a lost reply](#what-if-a-release-reply-is-lost) | Original receipt, rollback and peer version |
| Which teams can expand? | [Split a pooled result](#which-teams-can-expand) or [change a review bill](#try-a-changed-condition) | Matched acceptances and complete costs per team |

Record your call and what would reverse it in the [team decision record](#team-decision-record).

Use CPython 3.12 from the repository root. The lab runs offline. [The patch exercise](replay.py) executes the included fictional snippets in local subprocesses. It provides no sandbox. Keep untrusted code, private records and credentials out of the lab. See [safe use](SECURITY.md).

## Make the calls

**Stop before running the commands.** Give one reader the following facts. Ask them to write down a merge decision, a release decision and a decision for each team. For every hold, name who can clear it and what evidence would change the call.

1. An approved requirement permits files of **up to 100 rows**. Current code uses `rows < 100`. Patch A changes the operator to `<=`. Patch B changes the test to expect rejection at 100. Both proposed suites pass. Predict behavior at 99, 100 and 101. What if the owner cannot find the approved requirement?
2. Blue and Coral submit the same version 2 review instructions under policy p1. Both have a reviewer’s approval for the exact build. Protected CI, privacy and smoke checks passed. Before execution, p2 adds a mandatory security scan. Can a fresh scan alone clear either job? Can a renewed approval alone do it?
3. Each team compares 100 eligible changes with 100 comparable changes handled under the original process. The original process accepted 90 and cost $900. Both pilots have approval and no reported incident. Direct costs include manual fallback. Review and rework are separate.

| Team | Used assistant | Accepted | Direct | Review | Rework |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blue | 96 | 88 | $540 | $250 | $90 |
| Coral | 65 | 92 | $580 | $180 | $68 |

Hold expansion for missing evidence. Stop for a safety incident, fewer acceptances or higher cost per accepted change. With approval, continue a limited trial if one measure improves and neither worsens. Review a tie. Which team should keep v2? What would reverting a shared default change?

## Check the case

### 1. The reviewer checks the rule

```sh
python3 -ESB replay.py
```

Read the `99/100/101` columns. A gives `True True False`. B gives `True False False`, exactly the original behavior. A matches the inclusive rule. An approved **under 100** rule would select B. Missing authority produces `REVIEW`. The requirement owner resolves it before merge.

The decisive observation is one input, 100. [The independent expectations](test_decisions.py) live outside both proposed changes. A second reviewer running only the proposed tests would see two green results.

### 2. The release owner checks what can run now

```sh
python3 -ESB journey.py
```

The importer illustrates the review problem. The artifact in [the connected journey](journey.py) is a bundle of ten review instructions. The lab never builds the importer into that bundle.

Read `releases.blue` and `releases.coral` in the JSON. Both show the same sequence of comparisons.

| Evidence presented | Field | Decision |
| --- | --- | --- |
| Original approval and checks under p1 | `frozen_p1` | ALLOW |
| Same evidence under p2 | `fresh_p2` | HOLD |
| Add security scan, retain p1 approval | `security_scan_only` | HOLD |
| Renew for p2, omit scan | `renewed_without_scan` | HOLD |
| Renew for p2 and supply scan | `delivery` | ALLOW |

Only the final decision can change a pin. Each team gets its own receipt with team, version and digest. A changed file or missing required control leaves that team at v1 with no receipt and no expansion assessment. [The journey tests](test_journey.py) exercise both failures.

### 3. The director checks what earned another trial

Divide direct, review and rework costs **together** by accepted changes. Count an accepted change once, including a manual recovery. Usage uses all 100 eligible changes as its denominator. Dividing by assistant users would mix two different questions.

| Process | Calculation | Decision and owner |
| --- | --- | --- |
| Original | $900 / 90 = $10 | Director keeps this comparison fixed. |
| Blue | ($540 + $250 + $90) / 88 = $10 | STOP. Release owner rolls back and investigates two fewer acceptances. |
| Coral | ($580 + $180 + $68) / 92 = $9 | CONTINUE. Director can authorize another limited window. |

Read `applied_pins` before `final_pins`. Both teams reached v2. In `rollback.by_team.blue`, compare `reverses` with `releases.blue.receipt`. The new `receipt` identifies Blue’s v1 bundle. Check its digest against the SHA-256 of the compact JSON encoding of the sorted file names and file digests in [the approved manifest](skills.py). Coral stays at v2. The hypothetical `shared_revert_if_chosen` would also move Coral to v1.

## Trace the handoffs

Use this route when deciding where to add a control. The reader supplies the records in a real project. The rightmost column suggests the first check when the evidence breaks.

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

## Try a changed condition

Give a fresh reader Coral’s figures. Keep the 92 acceptances, $580 direct cost and $68 rework. Finance first loses the review bill, then recovers it. **Before running anything**, write the largest total review charge in cents that still allows continuation. Predict the next cent, the two teams’ final pins and who acts when the bill is missing.

```sh
python3 -ESB journey.py --missing-review
python3 -ESB journey.py --coral-review-cents 27200
python3 -ESB journey.py --coral-review-cents 27201
python3 -ESB -m unittest -v test_journey
```

A missing bill produces `REVIEW` and a null unit cost. Finance supplies the missing cost. Coral stays pinned at v2 while expansion waits. The release approval remains intact.

The ceiling is 92 × 1,000 − 58,000 − 6,800 = **27,200 cents**. At the ceiling Coral matches baseline unit cost and accepts two more changes. One cent higher, `92001/92` exceeds 1,000 cents even though both display as $10.00 to two decimals. [The decision rule](rollout.py) compares exact fractions. Both teams now stop for different reasons. Check both entries in `rollback.by_team` and both v1 pins. The Coral-only test raises Blue’s acceptances to 91 and shows Blue retaining v2.

## Team decision record

Copy one record per team and workflow. Set the observation window and acceptance rule before seeing results. Keep a separate set of cases outside assistant development. Compare similar risk and complexity, record exclusions, and inspect individual regressions even if averages improve.

```text
Team / workflow / window / accountable director:
Eligible work and exclusions / risk / fallback owner:
Approved requirement, edition and owner / disputed boundary:
Permitted context and tools / proposed change / changed tests:
Independent expected and observed behavior / reviewer / merge call:
Repository, revision, build digest / CI evidence / current policy:
Approval owner and expiry / exception scope, owner and expiry:
Execution decision / receipt / prior and current team pins:
Original and assisted windows, each with eligible, accepted and incidents:
Direct + review + rework / accepted for each window / missing costs:
Decision and reason / next owner / observation that would reverse it:
Rollback target and receipt / peer pins checked / resume authority:
```

For adoption, start with one willing team and a named reviewer. Budget time for review, training and fallback. Repeat on a comparable window before inviting another team. Check queue delay, escaped defects and incident severity alongside cost. The fictional ledger excludes setup and supplies no causal productivity evidence. The lab trusts identities, controls, clocks and costs. Its receipts are in-memory records. Authentication, durable audit, monitoring, real deployment and incident response remain the reader’s responsibility.

## What if a release reply is lost?

The release owner has a timeout after Blue applied v2 and then returned to v1. A retry based on the last known approval could put the failed version back. Check the original team, job, build digest and receiver receipt before any resend. Match the attempt to the cost ledger once. Preserve the later rollback and verify Coral’s version separately. If history is missing or disagrees, hold for reconciliation. A historical receipt can confirm a past action. It cannot grant current permission.

Inspect [the recovery exercise](recovery.py) before deciding whether to retry. The caller has no reply.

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

[Back to the exercises](README.md)
