# Decide where an AI pilot should expand

[Engineering map](map.md) · [Development choices](development.md) · [Release and recovery](release.md)

Two teams spent $52 less and got four more jobs accepted. Should both expand their AI pilot?

Start with [Priority’s acceptance count](#read-the-decision-at-the-right-level). You can lose work on one team and still improve the total. Then check the bill and the reviewer’s schedule.

If you already have the numbers, [check a third team](#check-a-third-team) against a deadline that cost alone can’t settle.

## Set the decision rights

For one team, start with a versioned checklist, an independent reviewer and someone who can restore the old process. Share a control when teams repeat the same check or one team’s mistake puts others at risk. The [NIST Secure Software Development Framework 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) describes how to assign responsibilities. Here’s one way to divide them.

| Decision | Shared responsibility | Team responsibility | Evidence to inspect |
| --- | --- | --- | --- |
| Who may use which tools? | Security approves data classes, providers and credential boundaries. | Lead limits context and tools to one workflow. | Allowed inputs, access expiry and one denied action |
| Who may accept a change? | Platform protects required checks and independent approval. | Qualified reviewer owns the domain examples. | Original expectation, observed result and reviewer identity |
| Who can make an exception? | Policy owner names nonwaivable checks and expiry rules. | Requester identifies exact artifact, reason and compensating check. | Separate approval and a test at expiry |
| Who can stop a release? | Incident lead can revoke a shared version. | Release owner can pin a safe local version. | Effective version by team, queued jobs and receiver history |
| Who pays for expansion? | Finance defines common cost boundaries. | Director owns the recommendation and the next review date. | Reconciled costs, outcomes and remaining review capacity |

Blue’s results slipped. Can you roll Blue back without disturbing Coral? And what happens to a job already in flight if the bundle itself is unsafe? Compare `in-flight` and `version-revoked`, then look at the exception when it expires.

```sh
python3 -ESB skills.py
python3 -ESB release_policy.py
```

[Team pins](../skills.py) change defaults. A job already in flight keeps its submitted version after a local rollback. [Release policy](../release_policy.py) evaluates the submitted job and blocks it if that version has been revoked. Neither command changes a real account or installation.

## Agree on the ledger before the pilot

Agree on eligible jobs, the observation period and what counts as accepted work. Allow time for corrections. Keep the original list outside either workflow. Compare job IDs **and descriptions** before adding up the results. Replacing a hard job with an easier one preserves the count.

Record labor, tools, review, rework and incidents. Include rejected attempts and manual fallback. Count a completed task once even if it took several attempts. Use the operation history to distinguish two paid attempts from two copies of one invoice.

Three figures answer different questions.

- **Coverage** is assisted jobs divided by eligible jobs. It describes use.
- **Outcome** is accepted jobs divided by eligible jobs. Compare counts too when the eligible population is fixed.
- **Unit cost** is the sum of direct, review and rework costs divided by accepted jobs. Show the total spend alongside it. If no job was accepted, leave unit cost undefined.

[The comparison](../rollout.py) takes the supplied totals on trust. It can’t check the jobs or the bills. A known safety incident stops the trial even if a bill is missing.

### Has the saving survived a week?

A team accepts the same 20 changes with a checklist and with an assistant. Both runs have approval and no incidents. The checklist cost $200 after seven days. The assisted run cost $180 after two days. Is the $20 saving real?

Give both runs seven full days of follow-up. A day-six correction leaves the job accepted, so the count stays at 20. Match the charge to the job and count it once.

- If Finance cannot verify the rework bill, keep the decision at `REVIEW`. The unconfirmed amount could erase the saving.
- A $30 correction brings the assisted total to $210, or $10.50 per acceptance against $10. `STOP` expansion and keep the checklist.
- If Finance confirms zero extra cost instead, $180 / 20 is $9. `CONTINUE` allows another limited trial.

A dated job list and the two bills suffice for this check. The script takes the totals you supply and cannot tell how long either cohort was observed.

## Read the decision at the right level

Run these examples from the repository root. They use fictional team records.

```sh
python3 -ESB dispatch.py
python3 -ESB pilot.py
python3 -ESB -m unittest -v test_dispatch test_pilot test_rollout
```

[Dispatch](../dispatch.py) gives Priority and Routine 50 eligible jobs each. Before the pilot, Priority had 48 accepted and Routine 40. In both comparisons below the director sees 88 acceptances rise to 92 and spending fall from $880 to $828.

- **46 Priority, 46 Routine.** Routine gained six. Two fewer Priority jobs were accepted. Stop the Priority trial and find out which jobs it lost. Routine qualifies for another limited trial.
- **48 Priority, 44 Routine.** Priority kept its acceptance count and cut its cost per acceptance from $10 to $9. Both qualify for another limited trial.
- **Same 48 and 44, but Priority’s rework bill is missing.** Ask Finance for the bill. Priority and Combined now read `REVIEW`. Routine still qualifies.

Even a team with the same jobs and the same acceptance count can lose a required outcome. Suppose two of three requests pass in each run. The new service fixes an address reply but skips a mandatory refund referral. [Check each action](runtime.md#run-a-paired-decision) and stop automatic refund replies. A missing receipt leaves the handoff unverified. A cheaper run and an available reviewer cannot prove delivery.

Before widening the trial, [check who can finish the reviews by the deadline](#can-the-reviewer-finish).

In [the wider pilot](../pilot.py), Blue has the highest use and two fewer acceptances. Violet costs about $8.72 per acceptance but has a safety incident. The workflow lead investigates Blue’s losses while the incident owner contains Violet’s incident. A low average cannot clear either stop.

## Price the next window

Coral’s original window costs $900 for 90 acceptances. The trial costs $828 for 92. The observed spending difference is $72. Cost per acceptance falls by $1. Multiplying that dollar by 92 gives $92, which assumes the original process could have supplied 92 acceptances at its average rate. Keep this extrapolation separate from the observed $72.

Suppose training and setup cost $180 once. At the same $72 spending difference per comparable window, two windows leave $36 unrecovered and three leave $36 after setup. If ongoing supervision adds $30 per window beyond costs already counted, the difference falls to $42. Four windows recover $168 and a fifth takes the total to $210. These are planning assumptions. The lab excludes setup and cannot predict future volume or savings.

Before approving the next window, ask whether the same people can complete the additional reviews by the deadline. Inspect qualified coverage for the affected workflow, including absences and escalations. If review delay grows, narrow eligibility or train reviewers on known failures and ordinary cases. Measure their disagreements against independent expectations before widening access.

## Write the next decision

For Coral, the director can consider another limited trial. Put that recommendation and the figures behind it, 92 acceptances for $828, in the [team decision record](../FIELD_GUIDE.md#team-decision-record). Reconcile the review bill before expanding. [One extra cent](../FIELD_GUIDE.md#try-a-changed-condition) can reverse the decision.

Retire a workflow if comparable runs repeatedly miss the acceptance target or the team can’t contain the risks. Remove obsolete access and exceptions, reconcile queued work and retain the evidence under your organization’s rules. A pilot decision grants no deployment rights.

## Can the reviewer finish?

A pilot reports 20 acceptances for $200 before and $180 after. All job IDs match. But job 07 used to require reconciling two invoices. Now it asks for one total.

Before [comparing costs](../rollout.py), check both job lists against the approved tasks. Look for blank IDs or descriptions, duplicates and substitutions. Ask who approved any rule that treats two tasks as equivalent. Both runs can agree on the wrong work.

A rerun with matching tasks confirms the totals. One qualified reviewer covers both teams from 08:00 to 10:00. Four existing reviews and two new ones arrive at 09:00. Each takes 15 uninterrupted minutes. Can the reviewer finish by 10:00?

- Six files need 90 minutes. The shift has 120, yet only 60 remain after arrival. Reserve the existing work and defer expansion. An unqualified observer cannot take a slot.
- If the **two new files** arrive at 08:00, reserve 08:00–08:30 for them. The original four still fit. A limited trial is feasible.
- If a second qualified reviewer instead becomes available from 09:30 until 10:00, two reviews fit exactly. A one-minute delay leaves only one complete slot. Reprice the trial if the extra coverage costs money.

**What if the extra half hour costs money?** A packing team checks 20 shipping labels. The supervisor matches each address and parcel number to the approved order. After a week, both methods pass all 20 checks on the same jobs. Both have approval and no incidents.

The old process cost $200. The new one cost $180 plus cover. Finance confirms a $20 fee. Would you fund another trial? What would change at $15 or $25?

<details>
<summary>Check the decision after paying for cover</summary>

At $20 both methods cost $10 per accepted label. With no improvement on either measure, the decision is `REVIEW`. At $15 the new cost is $9.75 per label, enough for another limited trial. At $25 it rises to $10.25. Stop expansion. If Finance cannot verify the fee, leave the cost open and wait for the bill.

</details>

The [next team](#check-a-third-team) met its cost target. The remaining question is whether a person took the job in time.

## Check a third team

Cedar handles R7, R8 and R9. The team lead checks each resolution against the request. The service owner also requires a staff member to take over R7 **within ten minutes of arrival**. A queue acknowledgment can’t prove a person took the job.

The [Cedar record](../examples/simulations/cedar.json) shows two acceptances in each run, including R7. The manual team spent $20 and recorded takeover at minute 8. The assisted team spent $18 and recorded minute 10. Would you continue if the assisted receipt said minute 11? What if it never arrived?

Run [the comparison](../third_team.py) with Python 3.12 from the source root. The temporary copies below change just the assisted receipt.

```sh
python3 -ESB third_team.py examples/simulations/cedar.json
work=$(mktemp -d)
python3 -ESB - "$work" <<'PY'
import json, sys
from pathlib import Path
case = json.loads(Path("examples/simulations/cedar.json").read_text())
for name, minute in [("late", 11), ("unknown", None)]:
    case["ai"]["receipts"]["R7"] = minute
    (Path(sys.argv[1]) / (name + ".json")).write_text(json.dumps(case))
PY
python3 -ESB third_team.py "$work/late.json"
python3 -ESB third_team.py "$work/unknown.json"
```

<details>
<summary>Check the takeover before interpreting the saving</summary>

Include all costs, even manual fallback. Cost per acceptance drops from 1,000 to 900 cents. [The cost comparison](../rollout.py) says `CONTINUE` in all three runs. The **last line** gives the team decision.

| Assisted R7 takeover | Team decision | What happens next |
|---|---|---|
| Minute 10 | CONTINUE | The deadline includes minute 10. The director can consider another limited trial. |
| Minute 11 | STOP | Keep the prior process. Investigate the missed handoff with the service owner. |
| No receipt | REVIEW | Ask the receiving team for the record. A missing observation cannot establish lateness. |

With a deadline of nine minutes, the original manual run still qualifies. The assisted run misses it, however much it saves.

</details>

### Bring another team

1. Copy `examples/simulations/cedar.json`. Agree on the team, distinct job IDs in `jobs`, a nonempty list of IDs needing staff takeover in `required` and the inclusive `deadline` in whole minutes. Keep IDs as strings. `"01"` and `"1"` identify different jobs.
2. Use the same tasks and follow-up period. Set `used` to the number of eligible jobs that used assistance and `approved` to `true`, `false` or `null` for pending approval. Enter the independently accepted IDs for each run. Each run needs its own `receipts` object. Enter elapsed minutes for required jobs only. Omit an unobserved entry or give it `null`.
3. Supply the incident count and separate direct, review and rework totals in integer cents. Use `null` for an unknown bill. Run `python3 -ESB third_team.py YOUR_FILE.json`. A completed comparison exits 0 even when it says `STOP`. Invalid input exits 2.

An assisted run stops if a required job was never accepted, even when it has a takeover receipt. A gap in the baseline requires review. A known violation takes precedence over missing evidence.

For one handoff, check the two timestamps directly. The script helps with larger batches. It can’t verify signatures, detect a rewritten task or tell whether [staff could cover the work](#can-the-reviewer-finish).

[Return to the factory decision](factory.md#decide-whether-to-expand) · [Record the recommendation](../FIELD_GUIDE.md#team-decision-record)
