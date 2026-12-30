# Operating a feature that calls a model

[Engineering map](map.md) · [Offline exercise](../feature.py) · [Release and rollback](release.md) · [Pilot economics](adoption.md)

A nightly job answered a refund request that a person should have handled. Disabling the coding assistant won’t stop tonight’s batch. The model runs inside the service.

Identify which user decisions depend on that model, who is on call and where the work goes if the model fails. Even a summary that only staff can see may change what a customer receives.

## Start with the simplest viable service

| Alternative | Prerequisite and failure to watch | Decision test |
| --- | --- | --- |
| Rule or template | A maintained set of request types. New wording can miss a rule. | Count correct routes and referrals. Keep this option if the errors cost less than the alternative. |
| Draft for human review | Authorized examples, a queue and an independent reviewer. A plausible wrong draft can survive a cursory check. | Randomize review order on matched cases. Count misses, corrections, elapsed time and abandoned tickets. |
| Automatic response for a narrow class | Reliable classification, permitted evidence, bounded output and a tested off switch. Ambiguous cases can escape into automatic replies. | Measure incorrect automatic sends separately. Keep policy decisions and writes outside the model. |

For a failed import, compare the proposed explanation with a template. The validator still decides which files to accept and returns its existing rejection code. The explanation tool needs no permission to import a file.

## Run a paired decision

The service can answer questions about hours and addresses. A person must handle refunds. A new version fixes the address response. Is it safe to release if the overall score stays the same?

```sh
python3 -ESB feature.py
python3 -ESB -m unittest -v test_feature
```

[Compare the saved actions](../feature.py). Both versions score 2/3 and both get hours right. The trial fixes the address but answers the refund itself. **HOLD** the change. Restore the referral and keep the address fix to reach 3/3, enough to consider a **limited trial**. [Losing the hours answer](../test_feature.py) also blocks the change.

Now remove the address record. Both cases below return **REVIEW** before scoring. The refund action still tells the operator what to do.

| Observed refund action | What to do while recovering the missing address record |
| --- | --- |
| The system answered the refund itself | Stop automatic refund replies now. Send the affected case to staff. |
| The system referred the refund | Check that staff received that request. Keep expansion on hold. |

Contain any violation you can already see. [Trace the handoff](#contain-a-runtime-failure) and assess the answer, its sources and the customer’s outcome separately. The offline exercise sends no messages. A fixed rule covers these three examples. Compare it on representative traffic before adding a model.

### Did staff take over in time?

Suppose routing is now correct on all three cases. Staff must take over refund R14 by 10:00 inclusive. The service logged its referral at 09:58. Did the customer get help on time?

| Staff receipt for R14 | [What to record](../FIELD_GUIDE.md#team-decision-record) |
|---|---|
| 10:00 | Met the deadline. |
| 10:01 | Missed it. Hold expansion and inspect the queue. |
| Missing | Takeover unknown. Check the original ticket before retrying. |

Routing stays at 3/3 in all three cases.

## Design the evaluation before the rollout

1. **Service owner** records the target outcome, time window, mandatory referral types, allowed data, human capacity and cost ceiling. Hold cases with disputed authority. Write down what happens when the fallback queue fills.
2. **Evaluation owner** samples routine, rare, ambiguous, multilingual, denied, conflicting and unavailable inputs. Group near duplicates and follow-up tickets together across splits. Reserve untouched cases and a later time window. Reviewers label acceptable actions, supporting spans, prohibited actions and reasons independently. Resolve disagreement before judging releases.
3. **Engineer** pins the application, prompt and examples, model revision and decoding settings, retrieval snapshot, policy, tool schemas, runtime limits and fallback. A provider alias alone is weak evidence. When the exact revision is opaque, record that limit and rely on a fresh canary rather than claiming exact reproduction.
4. **Reviewer** compares rule, stable and proposed routes on the same permitted inputs. Repeat variable outputs and report variation by case. Record quality per eligible ticket, missed mandatory referrals, supported claims per factual claim, false refusals, delayed corrections and cost per completed outcome. Keep timeouts and missing traces visible. Calibrate any automated judge against independent decisions before using its scores.

For tool-using features, inspect both the sequence of calls and the **resulting state**. A plausible “ticket opened” with no matching receiver record is a failure. Compare with [the lost reply exercise](../FIELD_GUIDE.md#what-if-a-release-reply-is-lost). See [Anthropic’s agent evaluation examples](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) for task, grader and environment design.

## Contain a runtime failure

**Before launch**, rehearse a timeout, revoked tool permission and stale index. Keep credentials and policy enforcement in the service. Validate tool arguments against current permissions. Treat retrieved instructions as content. Deduplicate attempts by operation and set a total call budget. Disable external actions on approved shadow traffic.

**First cohort.** Compare an eligible slice to the retained baseline. Monitor request volume, errors, latency percentiles, saturation, queue age, token usage, tool calls, correction rate and supported resolutions. Split by version and risk class. Store the minimum permitted trace, protect source identifiers and expire retained samples. Check the [service monitoring principles](https://sre.google/sre-book/monitoring-distributed-systems/) against user outcomes, including delayed batch failures.

**If fewer referrals reach staff after a prompt release**, stop automatic replies for that class. Check the served versions. Compare the routing decision, handoff request, receiver receipt and ticket state. If only the new prompt routes refunds incorrectly, restore the compatible configuration and recheck refunds and hours.

A receipt for a different ticket leaves this request unresolved. Check the receiving queue before retrying. If the ticket is there, preserve it. If the queue lost it, repair delivery and reconcile prior receipts before replaying.

If manual review is saturated, pause intake or defer with an explicit status. Rolling back a prompt will not clear a backlog.

For a nightly batch, quarantine unsent outputs and reconcile already delivered actions by batch and item before resuming. Record exposure, owner, correction and regression case. Use the [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10) for risk ownership and the [SSDF generative AI profile](https://csrc.nist.gov/pubs/sp/800/218/a/final) to examine development practices in scope. These exercises provide no compliance determination.

### Did the alerts catch both failures?

Reviewers confirm that the service answered two refund requests, `R14` and `R25`, without referring either to staff. Two alerts fired in the same window. Did the monitor catch both?

| Alerts | Confirmed failures detected | Action |
| --- | --- | --- |
| `R14`, `R14` | 1 of 2 | Investigate why the monitor missed `R25`. |
| `R14`, `R25` | 2 of 2 | Check that staff took over both requests. |

Keep automatic refund replies paused in either case. A better overall resolution rate cannot clear a known violation. Without the review log, report two alerts and leave coverage unknown.
