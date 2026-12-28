# Decide where an AI pilot should expand

[Engineering map](map.md) · [Development choices](development.md) · [Release and recovery](release.md)

A director sees lower cost and more accepted work. A team lead says two important jobs went unfinished. Both observations can be true. Start with the decision the director can actually make, such as whether to fund one more window for one workflow under a named reviewer.

## Set the decision rights

For a single team, begin with a versioned checklist, an independent reviewer and an owner who can restore the prior process. A shared control becomes useful when several teams repeat the same check, a shared dependency fails across teams or an exception can expose another unit. The [NIST Secure Software Development Framework 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) provides a reference for assigning development responsibilities and protecting software. The allocation below is an example.

| Decision | Shared responsibility | Team responsibility | Evidence to inspect |
| --- | --- | --- | --- |
| Who may use which tools? | Security approves data classes, providers and credential boundaries. | Lead limits context and tools to one workflow. | Allowed inputs, access expiry and one denied action |
| Who may accept a change? | Platform protects required checks and independent approval. | Qualified reviewer owns the domain examples. | Original expectation, observed result and reviewer identity |
| Who can make an exception? | Policy owner names nonwaivable checks and expiry rules. | Requester identifies exact artifact, reason and compensating check. | Separate approval and a test at expiry |
| Who can stop a release? | Incident lead can revoke a shared version. | Release owner can pin a safe local version. | Effective version by team, queued jobs and receiver history |
| Who pays for expansion? | Finance defines common cost boundaries. | Director owns the recommendation and the next review date. | Reconciled costs, outcomes and remaining review capacity |

**Test the boundary.** If Blue needs an earlier version because its own results slipped, preserve Coral’s working version. If a shared bundle is unsafe, a local rollback leaves other users exposed. Compare the `in-flight` and `version-revoked` rows below. The former retains its submitted version while the latter loses eligibility. Inspect the exception at expiry as a second check.

```sh
python3 -ESB skills.py
python3 -ESB release_policy.py
```

[Team pins](../skills.py) change defaults. [Release policy](../release_policy.py) evaluates a submitted job. Neither command changes a real account or installation.

## Agree on the ledger before the pilot

Freeze the workflow, observation window, eligibility criteria and definition of accepted work. Include rejected attempts, manual fallback and a period for late corrections. Keep the approved case list separate from either implementation. Before aggregating, compare identities and task descriptions. Replacing a difficult job with an easier one can improve a score while leaving both denominators unchanged.

Record direct labor and tools, separately metered review and rework, and any incident. Count a completed business task once even when it took several attempts. Include each legitimate charge once. A duplicate invoice and a second paid attempt need different treatment. Reconcile with the operation record before changing either total.

Use three views together.

- **Coverage** is assisted jobs divided by eligible jobs. It describes use.
- **Outcome** is accepted jobs divided by eligible jobs. Compare counts too when the eligible population is fixed.
- **Unit cost** is the sum of direct, review and rework costs divided by accepted jobs. Show the total spend alongside it. If no job was accepted, leave unit cost undefined.

[The decision rule](../rollout.py) evaluates supplied windows. It cannot prove the identity of the underlying jobs or the accuracy of the ledger. A known stop condition takes precedence over missing information. For example, an observed safety incident still stops the trial while a bill is missing.

## Read the decision at the right level

From the repository root, run these offline examples.

```sh
python3 -ESB dispatch.py
python3 -ESB pilot.py
python3 -ESB -m unittest -v test_dispatch test_pilot test_rollout
```

In [dispatch](../dispatch.py), each team has 50 eligible jobs. The pooled result moves from 88 accepted at $880 to 92 at $828. In the first comparison Priority falls from 48 to 46, while Routine gains six. Hold back Priority expansion and ask which cases changed. In the next comparison Priority retains 48 and Routine reaches 44. Both now qualify for another trial at exactly the same pooled result. Missing Priority rework in the last comparison leaves Priority and Combined at `REVIEW`. Routine’s evidence remains complete.

In [the wider pilot](../pilot.py), Blue has the highest use and two fewer acceptances. Violet costs about $8.72 per acceptance but has a safety incident. Assign the former to the workflow lead for investigation and the latter to the incident owner for containment. A low average cannot clear either stop.

## Price the next window

**Worked planning example.** Coral’s original window costs $900 for 90 acceptances. The trial costs $828 for 92. The observed spending difference is $72. Cost per acceptance falls by $1. Multiplying that dollar by 92 gives $92, which assumes the original process could have supplied 92 acceptances at its average rate. Keep this extrapolation separate from the observed $72.

Suppose training and setup cost $180 once. At the same $72 spending difference per comparable window, two windows leave $36 unrecovered and three leave $36 after setup. If ongoing supervision adds $30 per window beyond costs already counted, the difference falls to $42. Four windows recover $168 and a fifth takes the total to $210. These are planning assumptions. The lab excludes setup and cannot predict future volume or savings.

Before approving the next window, ask whether the same people can complete the additional reviews by the deadline. Inspect qualified coverage for the affected workflow, including absences and escalations. If review delay grows, narrow eligibility or train reviewers on known failures and ordinary cases. Measure their disagreements against independent expectations before widening access.

## Write the next decision

Use the [team decision record](../FIELD_GUIDE.md#team-decision-record). For Coral, record “limited trial,” the named director, the 92 acceptances and the $828 cost. Require the next matched window and a reconciled review bill before expanding. [Change the bill by one cent](../FIELD_GUIDE.md#try-a-changed-condition) to find the point at which the recommendation reverses.

Retire a workflow if comparable windows repeatedly miss its acceptance floor or the team cannot contain its risks. Remove obsolete access and outstanding exceptions, reconcile queued actions and preserve the decision evidence under the organization’s retention rules. Continuing a pilot grants no authority to deploy a particular build.

## Can the reviewer finish?

**Try a second decision.** A fictional review pilot reports 20 acceptances for $200 before and $180 after, including all costs. The team kept every job ID, but job 07 changed from reconciling two invoices to reading one total. Treat the saving as unproved. Compare each arm with an independently frozen mapping from job to approved task. Check nonblank IDs and task descriptions, duplicates, substitutions and approval of any equivalence rule before running the [aggregate comparison](../rollout.py). Two arms can agree with each other and both differ from the approved work.

After an exact rerun, suppose the totals stand. One qualified reviewer covers both teams from 08:00 to 10:00. Four existing reviews arrive at 09:00. Each takes 15 uninterrupted minutes. Two new files are ready at 09:00. Can they finish by 10:00?

- Six files need 90 minutes. The shift has 120, yet only 60 remain after arrival. Reserve the existing work and defer expansion. An unqualified observer cannot take a slot.
- If the files arrive at 08:00, reserve 08:00–08:30 and keep existing work unchanged. A limited trial is feasible.
- If a second qualified reviewer instead becomes available from 09:30 until 10:00, two reviews fit exactly. A one-minute delay leaves only one complete slot. Reprice the trial if the extra coverage costs money.

This is a planning check alongside the script. Its economics rule has no roster, job text or deadline. A sponsor needs evidence for all three before acting.
