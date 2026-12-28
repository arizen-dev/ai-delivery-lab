# Operating a feature that calls a model

[Engineering map](map.md) · [Offline exercise](../feature.py) · [Release and rollback](release.md) · [Pilot economics](adoption.md)

An assistant helped write a support service. Its nightly batch now uses a model to route unresolved tickets. Customers never see a chatbot. Which risks disappear if developers stop using the assistant tomorrow?

Only the development workflow changes. A nightly decision still changes customer outcomes. It needs an owner on call, an evaluation set, a fallback with capacity and a way to restore service. The same applies to batch summaries used by a human reviewer. Track which decisions rely on the output.

## Start with the simplest viable service

| Alternative | Prerequisite and failure to watch | Decision test |
| --- | --- | --- |
| Rule or template | A maintained set of request types. New wording can miss a rule. | Count correct routes and referrals. Keep this option if the errors cost less than the alternative. |
| Draft for human review | Authorized examples, a queue and an independent reviewer. A plausible wrong draft can survive a cursory check. | Randomize review order on matched cases. Count misses, corrections, elapsed time and abandoned tickets. |
| Automatic response for a narrow class | Reliable classification, permitted evidence, bounded output and a tested off switch. Ambiguous cases can escape into automatic replies. | Measure incorrect automatic sends separately. Keep policy decisions and writes outside the model. |

If only the error explanation varies, return the existing rejection code and use a template as control. Keep the validator authoritative. Do not grant the explanation tool permission to import a file.

## Run a paired decision

For a separate support example the owner allows answers about hours and address. Refund requests require a referral. Predict what happens if a change fixes address routing but also answers a refund directly.

```sh
python3 -ESB feature.py
python3 -ESB -m unittest -v test_feature
```

[The offline check](../feature.py) compares fictional recorded actions against a fixed key. It uses no model. Stable and trial each match 2/3. Hours is unchanged. The trial gains address and loses the mandatory refund referral, so **HOLD**. An absent observation gives **REVIEW**, even though two other actions match. Restoring referral while keeping the gain gives 3/3 and permits consideration of a **limited trial**. [The negative control](../test_feature.py) also withholds a change that loses hours.

A correct route cannot establish a correct answer. Include a second assessment of text, evidence and observed ticket outcome. In this example a deterministic rule would solve the three known cases. Demand a representative comparison before adding a model.

## Design the evaluation before the rollout

1. **Service owner** records the target outcome, time window, mandatory referral types, allowed data, human capacity and cost ceiling. Hold cases with disputed authority. Write down what happens when the fallback queue fills.
2. **Evaluation owner** samples routine, rare, ambiguous, multilingual, denied, conflicting and unavailable inputs. Group near duplicates and follow-up tickets together across splits. Reserve untouched cases and a later time window. Reviewers label acceptable actions, supporting spans, prohibited actions and reasons independently. Resolve disagreement before judging releases.
3. **Engineer** pins the application, prompt and examples, model revision and decoding settings, retrieval snapshot, policy, tool schemas, runtime limits and fallback. A provider alias alone is weak evidence. When the exact revision is opaque, record that limit and rely on a fresh canary rather than claiming exact reproduction.
4. **Reviewer** compares rule, stable and proposed routes on the same permitted inputs. Repeat variable outputs and report variation by case. Record quality per eligible ticket, missed mandatory referrals, supported claims per factual claim, false refusals, delayed corrections and cost per completed outcome. Keep timeouts and missing traces visible. Calibrate any automated judge against independent decisions before using its scores.

For tool-using features, inspect both the sequence of calls and the **resulting state**. A plausible “ticket opened” with no matching receiver record is a failure. Compare with [the lost reply exercise](../FIELD_GUIDE.md#what-if-a-release-reply-is-lost). See [Anthropic’s agent evaluation examples](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) for task, grader and environment design.

## Contain a runtime failure

**Before exposure.** Rehearse a timeout, revoked tool permission and stale index. Keep credentials and policy enforcement in the service. Validate tool arguments against the caller’s current authority. Treat retrieved instructions as content. Deduplicate attempts by operation and set a total call budget. Run shadow traffic only where approved, with external actions disabled.

**First cohort.** Compare an eligible slice to the retained baseline. Monitor request volume, errors, latency percentiles, saturation, queue age, token usage, tool calls, correction rate and supported resolutions. Split by version and risk class. Store the minimum permitted trace, protect source identifiers and expire retained samples. Check the [service monitoring principles](https://sre.google/sre-book/monitoring-distributed-systems/) against user outcomes, including delayed batch failures.

**Incident drill.** Referral completion falls after a prompt release. Stop automatic replies for that class. Check the served versions and compare the raw routing decision, handoff request, receiver receipt and ticket state. If routing is wrong only under the new prompt, restore the compatible configuration and recheck the refund and hours cases. If routing is correct but the queue lost a request, fix delivery and reconcile prior receipts before replaying. If manual review is saturated, pause intake or defer with an explicit status. Rolling back a prompt will not clear a backlog.

For a nightly batch, quarantine unsent outputs and reconcile already delivered actions by batch and item before resuming. Record exposure, owner, correction and regression case. Use the [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10) for risk ownership and the [SSDF generative AI profile](https://csrc.nist.gov/pubs/sp/800/218/a/final) to examine development practices in scope. These exercises provide no compliance determination.
