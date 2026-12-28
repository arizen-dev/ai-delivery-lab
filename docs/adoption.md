# Decide where an AI pilot should expand

[Engineering map](map.md) · [Development choices](development.md) · [Release and recovery](release.md)

A director deciding where to expand an AI pilot needs to know which teams kept their accepted work, what each team spent and who can review the additional work. A combined report can hide a loss in one team.

In the Dispatch example, the two teams together spent $52 less and got four more jobs accepted. Before recommending another trial for both, ask for [Priority’s acceptance count before and after the change](#read-the-decision-at-the-right-level).

## Set the decision rights

For a single team, begin with a versioned checklist, an independent reviewer and an owner who can restore the prior process. A shared control becomes useful when several teams repeat the same check, a shared dependency fails across teams or an exception can expose another unit. The [NIST Secure Software Development Framework 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) provides a reference for assigning development responsibilities and protecting software. The allocation below is an example.

| Decision | Shared responsibility | Team responsibility | Evidence to inspect |
| --- | --- | --- | --- |
| Who may use which tools? | Security approves data classes, providers and credential boundaries. | Lead limits context and tools to one workflow. | Allowed inputs, access expiry and one denied action |
| Who may accept a change? | Platform protects required checks and independent approval. | Qualified reviewer owns the domain examples. | Original expectation, observed result and reviewer identity |
| Who can make an exception? | Policy owner names nonwaivable checks and expiry rules. | Requester identifies exact artifact, reason and compensating check. | Separate approval and a test at expiry |
| Who can stop a release? | Incident lead can revoke a shared version. | Release owner can pin a safe local version. | Effective version by team, queued jobs and receiver history |
| Who pays for expansion? | Finance defines common cost boundaries. | Director owns the recommendation and the next review date. | Reconciled costs, outcomes and remaining review capacity |

**Test the boundary.** If Blue needs an earlier version because its own results slipped, preserve Coral’s working version. If a shared bundle is unsafe, a local rollback leaves other users exposed. Before running the commands, predict which job can still run after a local rollback or a shared revocation. Compare the `in-flight` and `version-revoked` rows in the output, then inspect the exception at expiry.

```sh
python3 -ESB skills.py
python3 -ESB release_policy.py
```

[Team pins](../skills.py) change defaults. A job already in flight keeps its submitted version after a local rollback. [Release policy](../release_policy.py) evaluates the submitted job and blocks it if that version has been revoked. Neither command changes a real account or installation.

## Agree on the ledger before the pilot

Freeze the workflow, observation window, eligibility criteria and definition of accepted work. Include rejected attempts, manual fallback and a period for late corrections. Keep the approved case list separate from either implementation. Before aggregating, compare identities and task descriptions. Replacing a difficult job with an easier one can improve a score while leaving both denominators unchanged.

Record direct labor and tools, separately metered review and rework, and any incident. Count a completed business task once even when it took several attempts. Include each legitimate charge once. A duplicate invoice and a second paid attempt need different treatment. Reconcile with the operation record before changing either total.

Use three views together.

- **Coverage** is assisted jobs divided by eligible jobs. It describes use.
- **Outcome** is accepted jobs divided by eligible jobs. Compare counts too when the eligible population is fixed.
- **Unit cost** is the sum of direct, review and rework costs divided by accepted jobs. Show the total spend alongside it. If no job was accepted, leave unit cost undefined.

[The decision rule](../rollout.py) evaluates supplied windows. It cannot prove the identity of the underlying jobs or the accuracy of the ledger. A known stop condition takes precedence over missing information. For example, an observed safety incident still stops the trial while a bill is missing.

### Has the saving survived a week?

On paper, a team compares a checklist with an assistant on the same 20 changes. Both runs finish with all 20 accepted, approval in place and no incidents. Allow seven days after each run finishes for corrections. The checklist cost $200 through day seven. The assisted run shows $180 on day two. Can the director count a $20 saving?

Wait until both cohorts have seven full days of follow-up. Match corrections to the original jobs and count each charge once. A day-six fix keeps the change accepted, so the denominator stays at 20.

- If Finance cannot verify the rework bill, keep the decision at `REVIEW`. The unconfirmed amount could erase the saving.
- A $30 correction brings the assisted total to $210, or $10.50 per acceptance against $10. `STOP` expansion and keep the checklist.
- If Finance confirms zero extra cost instead, $180 / 20 is $9. `CONTINUE` allows another limited trial.

A dated job list and the two bills suffice for this check. The script takes the totals you supply and cannot tell how long either cohort was observed.

## Read the decision at the right level

From the repository root, run these offline examples.

```sh
python3 -ESB dispatch.py
python3 -ESB pilot.py
python3 -ESB -m unittest -v test_dispatch test_pilot test_rollout
```

In [dispatch](../dispatch.py), each team has 50 eligible jobs. Priority used to get 48 accepted and Routine 40. The first two comparisons look identical on the director’s report. Acceptances rise from 88 to 92 and spending falls from $880 to $828.

- **46 Priority, 46 Routine.** Routine gained six. Two fewer Priority jobs were accepted. Stop the Priority trial and find out which jobs it lost. Routine qualifies for another limited trial.
- **48 Priority, 44 Routine.** Priority kept its acceptance count and cut its cost per acceptance from $10 to $9. Both qualify for another limited trial.
- **Same 48 and 44, but Priority’s rework bill is missing.** Ask Finance for the bill. Priority and Combined now read `REVIEW`. Routine still qualifies.

Even a team with the same jobs and the same acceptance count can lose a required outcome. Suppose two of three requests pass in each run. The new service fixes an address reply but skips a mandatory refund referral. [Check each action](runtime.md#run-a-paired-decision) and stop automatic refund replies. A missing receipt leaves the handoff unverified. A cheaper run and an available reviewer cannot prove delivery.

Before widening the trial, [check who can finish the reviews by the deadline](#can-the-reviewer-finish).

In [the wider pilot](../pilot.py), Blue has the highest use and two fewer acceptances. Violet costs about $8.72 per acceptance but has a safety incident. The workflow lead investigates Blue’s losses while the incident owner contains Violet’s incident. A low average cannot clear either stop.

## Price the next window

**Worked planning example.** Coral’s original window costs $900 for 90 acceptances. The trial costs $828 for 92. The observed spending difference is $72. Cost per acceptance falls by $1. Multiplying that dollar by 92 gives $92, which assumes the original process could have supplied 92 acceptances at its average rate. Keep this extrapolation separate from the observed $72.

Suppose training and setup cost $180 once. At the same $72 spending difference per comparable window, two windows leave $36 unrecovered and three leave $36 after setup. If ongoing supervision adds $30 per window beyond costs already counted, the difference falls to $42. Four windows recover $168 and a fifth takes the total to $210. These are planning assumptions. The lab excludes setup and cannot predict future volume or savings.

Before approving the next window, ask whether the same people can complete the additional reviews by the deadline. Inspect qualified coverage for the affected workflow, including absences and escalations. If review delay grows, narrow eligibility or train reviewers on known failures and ordinary cases. Measure their disagreements against independent expectations before widening access.

## Write the next decision

Use the [team decision record](../FIELD_GUIDE.md#team-decision-record). For Coral, record “limited trial,” the named director, the 92 acceptances and the $828 cost. Require the next matched window and a reconciled review bill before expanding. [Change the bill by one cent](../FIELD_GUIDE.md#try-a-changed-condition) to find the point at which the recommendation reverses.

Retire a workflow if comparable windows repeatedly miss its acceptance floor or the team cannot contain its risks. Remove obsolete access and outstanding exceptions, reconcile queued actions and preserve the decision evidence under the organization’s retention rules. Continuing a pilot grants no authority to deploy a particular build.

## Can the reviewer finish?

A fictional review pilot reports 20 acceptances for $200 before and $180 after, including all costs. The team kept every job ID, but job 07 changed from reconciling two invoices to reading one total. Treat the saving as unproved. Compare both runs with an independent list of job IDs and approved tasks fixed before the trial. Check nonblank IDs and task descriptions, duplicates, substitutions and approval of any equivalence rule before running the [aggregate comparison](../rollout.py). Both runs could agree with each other and still differ from the approved work.

After an exact rerun, suppose the totals stand. One qualified reviewer covers both teams from 08:00 to 10:00. Four existing reviews arrive at 09:00. Each takes 15 uninterrupted minutes. Two new files are ready at 09:00. Can they finish by 10:00?

- Six files need 90 minutes. The shift has 120, yet only 60 remain after arrival. Reserve the existing work and defer expansion. An unqualified observer cannot take a slot.
- If the files arrive at 08:00, reserve 08:00–08:30 and keep existing work unchanged. A limited trial is feasible.
- If a second qualified reviewer instead becomes available from 09:30 until 10:00, two reviews fit exactly. A one-minute delay leaves only one complete slot. Reprice the trial if the extra coverage costs money.

This is a planning check alongside the script. Its economics rule has no roster, job text or deadline. A sponsor needs evidence for all three before acting.
