# Operating a feature that calls a model

[Engineering map](map.md) · [Offline exercise](../feature.py) · [Release and rollback](release.md) · [Pilot economics](adoption.md)

A model can affect customers through a nightly batch that routes unresolved tickets or through a summary a human reviewer uses to make a decision. Customers may never see a chatbot.

If a coding assistant helped write the service, retiring the assistant changes how developers work. The nightly batch still routes tickets. Identify the decisions that depend on the model and who is on call for them. The service needs an evaluation set, a fallback with enough capacity and a way to restore service.

## Start with the simplest viable service

| Alternative | Prerequisite and failure to watch | Decision test |
| --- | --- | --- |
| Rule or template | A maintained set of request types. New wording can miss a rule. | Count correct routes and referrals. Keep this option if the errors cost less than the alternative. |
| Draft for human review | Authorized examples, a queue and an independent reviewer. A plausible wrong draft can survive a cursory check. | Randomize review order on matched cases. Count misses, corrections, elapsed time and abandoned tickets. |
| Automatic response for a narrow class | Reliable classification, permitted evidence, bounded output and a tested off switch. Ambiguous cases can escape into automatic replies. | Measure incorrect automatic sends separately. Keep policy decisions and writes outside the model. |

For example, if only the explanation of a failed import varies, compare it with a template. The validator still decides which files to accept and returns the existing rejection code. Do not grant the explanation tool permission to import a file.

## Run a paired decision

In this support exercise, the service owner allows answers about hours and address. Refund requests require a referral. Predict what happens if a change fixes address routing but also answers a refund directly.

```sh
python3 -ESB feature.py
python3 -ESB -m unittest -v test_feature
```

[The offline check](../feature.py) compares saved actions with the owner’s rule. Each version gets two of three right. Both handle hours correctly. The trial fixes the address but answers the refund itself. **HOLD** the change. Restoring the referral while keeping the gain gives 3/3 and permits consideration of a **limited trial**. [Losing the hours answer](../test_feature.py) also blocks the change.

Now suppose the address record is missing. The program returns **REVIEW** before scoring either case below. Read the actions you still have.

| Observed refund action | What to do while recovering the missing address record |
| --- | --- |
| The system answered the refund itself | Stop automatic refund replies now. Send the affected case to staff. |
| The system referred the refund | Check that staff received that request. Keep expansion on hold. |

While the score is incomplete, act on any violation the available records already show. The exercise never sends a message or classifies new wording. [Trace the handoff](#contain-a-runtime-failure) and assess the answer text, evidence and ticket outcome separately. A fixed rule covers these three known cases. Compare it on representative traffic before adding a model.

### Did staff take over in time?

Keep the corrected 3/3 routing result, including the hours and address answers. On paper, staff must take over refund R14 by 10:00 inclusive. The service logged a referral at 09:58. What would you enter in the [team decision record](../FIELD_GUIDE.md#team-decision-record)?

Without a matching staff receipt, leave completion unknown and check the original ticket before retrying. A receipt showing takeover at 10:00 meets the deadline. Change only that time to 10:01 and the team missed the target. Hold expansion and inspect the queue. The routing score stays 3/3 in all three cases.

## Design the evaluation before the rollout

1. **Service owner** records the target outcome, time window, mandatory referral types, allowed data, human capacity and cost ceiling. Hold cases with disputed authority. Write down what happens when the fallback queue fills.
2. **Evaluation owner** samples routine, rare, ambiguous, multilingual, denied, conflicting and unavailable inputs. Group near duplicates and follow-up tickets together across splits. Reserve untouched cases and a later time window. Reviewers label acceptable actions, supporting spans, prohibited actions and reasons independently. Resolve disagreement before judging releases.
3. **Engineer** pins the application, prompt and examples, model revision and decoding settings, retrieval snapshot, policy, tool schemas, runtime limits and fallback. A provider alias alone is weak evidence. When the exact revision is opaque, record that limit and rely on a fresh canary rather than claiming exact reproduction.
4. **Reviewer** compares rule, stable and proposed routes on the same permitted inputs. Repeat variable outputs and report variation by case. Record quality per eligible ticket, missed mandatory referrals, supported claims per factual claim, false refusals, delayed corrections and cost per completed outcome. Keep timeouts and missing traces visible. Calibrate any automated judge against independent decisions before using its scores.

For tool-using features, inspect both the sequence of calls and the **resulting state**. A plausible “ticket opened” with no matching receiver record is a failure. Compare with [the lost reply exercise](../FIELD_GUIDE.md#what-if-a-release-reply-is-lost). See [Anthropic’s agent evaluation examples](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) for task, grader and environment design.

## Contain a runtime failure

**Before exposure.** Rehearse a timeout, revoked tool permission and stale index. Keep credentials and policy enforcement in the service. Validate tool arguments against the caller’s current authority. Treat retrieved instructions as content. Deduplicate attempts by operation and set a total call budget. Run shadow traffic only where approved, with external actions disabled.

**First cohort.** Compare an eligible slice to the retained baseline. Monitor request volume, errors, latency percentiles, saturation, queue age, token usage, tool calls, correction rate and supported resolutions. Split by version and risk class. Store the minimum permitted trace, protect source identifiers and expire retained samples. Check the [service monitoring principles](https://sre.google/sre-book/monitoring-distributed-systems/) against user outcomes, including delayed batch failures.

**Incident drill.** Referral completion falls after a prompt release. Stop automatic replies for that class. Check the served versions and compare the raw routing decision, handoff request, receiver receipt and ticket state. If routing is wrong only under the new prompt, restore the compatible configuration and recheck the refund and hours cases.

Match each receipt to the exact request. A receipt for another ticket leaves delivery unresolved. Check the receiving queue before retrying. If the ticket is already there, keep it and avoid a duplicate. If the queue lost it, repair delivery and reconcile prior receipts before replaying.

If manual review is saturated, pause intake or defer with an explicit status. Rolling back a prompt will not clear a backlog.

For a nightly batch, quarantine unsent outputs and reconcile already delivered actions by batch and item before resuming. Record exposure, owner, correction and regression case. Use the [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10) for risk ownership and the [SSDF generative AI profile](https://csrc.nist.gov/pubs/sp/800/218/a/final) to examine development practices in scope. These exercises provide no compliance determination.

### Did the alerts catch both failures?

In a paper exercise, reviewers independently confirm that two refund requests, `R14` and `R25`, received automatic answers when staff should have handled them. The monitor emitted two alerts in the same window. Match each alert to its request before counting coverage.

| Alerts | Confirmed failures detected | Action |
| --- | --- | --- |
| `R14`, `R14` | 1 of 2 | Investigate why the monitor missed `R25`. |
| `R14`, `R25` | 2 of 2 | Check that staff took over both requests. |

Both runs still require containment. Keep automatic refund replies paused even if the overall resolution rate improved. If the review log is missing, report two alerts and unknown coverage. An alert count alone cannot establish how many failures occurred. Investigate any known violation immediately.
