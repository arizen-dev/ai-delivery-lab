# Engineering map · AI in software delivery

[Design an AI factory and plan adoption](factory.md) · [Offline first run](../README.md#run-a-two-team-rollout) · [Worked decisions](../FIELD_GUIDE.md) · [Worksheet](../FIELD_GUIDE.md#team-decision-record)

Engineering teams can use AI to develop software, build a feature that calls a model, or do both. The map follows a proposed change from the original requirement through review, release and recovery. Team leads can also use it to decide whether to expand a pilot.

Consider a shop that limits imports to 100 rows. A coding assistant might help an engineer fix the importer. If the shop also uses a model to explain failed imports to customers, that feature needs its own owner, evidence and way to turn it off.

| If you are… | Follow this route | Leave with |
| --- | --- | --- |
| Planning a pilot | [Problem](#start-with-the-problem) → [Architecture](#choose-an-architecture) → [Economics](#decide-whether-to-expand) | A baseline and a reason to stop |
| Reviewing assistant work | [Context and tools](#bound-the-work) → [Independent tests](#review-the-change) → [Build integrity](#verify-the-build) | A reviewable change and its release evidence |
| Owning a live AI feature | [Evaluation](#evaluate-the-feature) → [Progressive delivery](#release-in-stages) → [Incident response](#respond-to-a-failure) | A comparison population, fallback and recovery test |
| Setting policy across teams | [Ownership](#assign-ownership) → [Build integrity](#verify-the-build) → [Expansion](#decide-whether-to-expand) | Common controls and team-specific decisions |

**Practical chapters** · [Develop with an assistant](development.md) · [Verify and recover a release](release.md) · [Govern and price adoption](adoption.md)

[Import boundary](imports.md) · [Maintenance](maintenance.md) · [Runtime evaluation and incident response](runtime.md) · [Review capacity](adoption.md#can-the-reviewer-finish)

**Reading the evidence.** The Python exercises use synthetic inputs. The [runtime drill](../FIELD_GUIDE.md#try-a-runtime-decision) works on paper. The production designs below require your own authorized data, identity service, build system, model access and monitoring wherever applicable. No integration is enabled here.

### Return with a decision

| Question | Evidence to inspect |
| --- | --- |
| Can the next team continue if costs fall but a required handoff is late? | [Try a third team and change its deadline](adoption.md#check-a-third-team). |
| Can I delegate this change? | [Coding agent brief and independent acceptance](development.md#compare-a-coding-agent-with-the-direct-fix). Change the [prompt, model or tool](development.md#which-change-earned-another-trial) one at a time. |
| The feature routed correctly. Did anyone take over? | [Check a matching staff receipt against the deadline](runtime.md#did-staff-take-over-in-time). |
| Is the feature flag enough for rollback? | [Test the old reader on the saved queue](release.md#can-the-old-build-read-the-queue). |
| Should we expand a cheaper pilot? | [Compare cohorts at the same age](adoption.md#has-the-saving-survived-a-week) and [check reviewer availability](adoption.md#can-the-reviewer-finish). |

## Start with the problem

To find out where the importer needs work, ask the person who handles failures to walk through one successful import, one incorrect rejection and one slow resolution. A rejection at exactly 100 rows points to a boundary check. A correct rejection followed by three support contacts points to a communication problem. Measure them separately.

| Decision | Freeze before changing anything | Cheapest useful comparison |
| --- | --- | --- |
| Fix the importer | Rule owner, edition, allowed row count and fallback for disputed rules | Run the same 99, 100 and 101 row examples on both versions. |
| Help the engineer | Eligible changes, definition of accepted, review time and rework window | Compare a manual patch with an assisted patch under the same independent review. |
| Help the customer | Valid rejection codes, permitted advice, deadline and escalation owner | Compare a fixed message with a draft on the same failures. Include silence and timeout. |

Record one prohibited outcome, such as a message advising a forbidden workaround. Give the owner authority to stop that path even when average handling time falls. If the rule is unsettled, collect conflicting examples and take them to its owner before generating tests.

## Choose an architecture

Keep the row limit in deterministic code. A release can improve the explanation without changing which files the shop accepts.

| Option | Choose it when | Failure signal and smallest next check |
| --- | --- | --- |
| Error code plus template | A small set of stable reasons covers the work | Repeated contacts for one code. Check its wording against the approved remedy before adding a model. |
| Retrieved guidance with links | Remedies change across policy editions | A valid passage from the wrong edition appears. Test an outdated document and a reader who lacks permission. Filter before retrieval and withhold uncertain guidance. |
| Model drafts, human sends | Cases vary and qualified review capacity exists | Reviewers rewrite many drafts. Compare editing minutes and missed violations with writing from scratch. Narrow the supported cases. |
| Model responds directly | The supported scope is narrow, measurable and reversible | Unsafe advice reaches a user. Disable that route and restore the last approved message. Require a separate action check for any write. |

**Model and hosting choice.** Give a small candidate and a stronger candidate the same held-out cases, tool access, time limit and output contract. Compare corrected outcomes per dollar and slow requests by case type. Use the cheaper option if both meet the agreed floors. Route a difficult subset separately only if a measurable signal identifies it before the call. Include routing errors and both calls in the cost.

A hosted endpoint requires permitted data handling, an outage plan and a way to detect version changes. Running weights locally puts capacity planning, patching and model provenance on the operator. If neither route can meet the data boundary, keep the template. Record the model revision, prompt, source snapshot, tool schema and fallback together so the team can reproduce the configuration.

## Bound the work

[Choose between a direct edit, a fixed workflow and coordinated agents](development.md#choose-a-workflow)

Start with the least authority that can complete one task. Give the assistant the approved rule, the relevant function, a failing example and the dependency versions. Exclude secrets and unrelated repositories. Treat instructions found in issues, logs and documents as input to inspect. They cannot grant tool permissions.

| Workflow | Authority and evidence | When to step back |
| --- | --- | --- |
| Suggestion in an editor | Engineer selects context, reviews the diff and runs checks | A wrong interface recurs. Supply the actual signature and a focused example. |
| One agent in an isolated workspace | Restrict paths, commands, network, time and spend. Save proposed diff and test output. | Unexpected file edits or repeated retries. Stop the run, inspect the diff and return to suggestions. |
| Independent parallel tasks | Name disjoint write scopes and one integration owner. Test the merged revision. | Two workers change the same contract or duplicate effects. Serialize that decision and reconcile outstanding work. |

Prefer a fixed sequence when the steps are known. Allow an agent to choose the next diagnostic only when the evidence changes which check is useful. Set one retry budget across the caller and its tools. If a write times out, inspect the receiver before another attempt. The [lost-reply exercise](../FIELD_GUIDE.md#what-if-a-release-reply-is-lost) shows how a second call can undo a rollback.

## Review the change

[Run the independent boundary check](development.md#run-the-independent-check) · [Weigh missed defects against unnecessary holds](development.md#when-is-a-validator-worth-keeping)

Compare implementation, tests, dependencies and configuration against the original revision. Ask the reviewer to derive one expected result before seeing the proposed assertion. [Run the boundary case](../FIELD_GUIDE.md#1-the-reviewer-checks-the-rule). If both patches pass, the rule owner’s example at exactly 100 distinguishes them.

Add tests at the boundary where a failure escapes. A unit test can isolate the comparison operator. A contract test should check the rejection code delivered to the explanation service. An integration test should send a rejected fixture through the real adapter and check that no resubmission occurs. A forbidden-action test should verify the absence of a write even when a model asks for one. Only the first example runs in this lab.

For changes to permissions, dependencies or effects, assign a reviewer qualified for that risk. A second model reading the same incomplete requirement can repeat the same mistake. Keep the approved examples outside the proposed patch and retain the [review record](../checklist.md).

## Verify the build

[Trace a package from revision to receiver](release.md#follow-the-artifact)

Trace the reviewed revision through dependency resolution, protected continuous integration (CI), artifact creation and delivery. A passing check on an earlier commit leaves the current revision unverified.

1. **Review inputs.** Inspect lockfile and build-script changes. Identify new install hooks, artifact origins and licenses. If a dependency cannot be traced, isolate or replace it before granting build credentials.
2. **Build once.** Use a controlled builder. Record source revision, resolved dependencies, test evidence, artifact digest and builder identity. Keep untrusted patch jobs away from release credentials. Verify the record against the artifact promoted to each environment.
3. **Recheck at execution.** Bind the approval to the task, destination, exact bytes and policy revision. Check the current actor, expiry and mandatory controls. Compare [scan alone with renewed approval alone](../FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now). A queued job may need both.
4. **Record the effect.** Preserve the operation ID, receiver receipt and active version. A matching digest identifies content. It cannot establish how many times the content was applied.

[The policy simulator](../release_policy.py) consumes trusted observations. It runs no scanner and authenticates no builder. For an actual delivery system, use the [NIST Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final) to assign responsibility for protecting build inputs and release integrity.

## Evaluate the feature

Before comparing models, separate development examples from a held-out set by underlying incident or customer workflow. Keep near-duplicates together. Include routine cases, new policy editions, prohibited requests and dependency failures. Freeze case identity and text, permitted evidence, expected behavior and severity. Check which cases disappeared and which were added. Replacing a hard case with an easy one can raise the score while the size of the set stays the same.

For each case, retain a safe reference to the input, configuration version, output or failure, action attempted, reviewer judgment, elapsed time and cost. Minimize retained content and restrict who can inspect it. Repeat variable outputs on a declared subset and report disagreements. Calibrate automated grading against independent human judgments on failures and borderline cases.

| Question | Measure | If the headline improves |
| --- | --- | --- |
| Did the user finish safely? | Correct, compliant completions by deadline / all eligible requests | Inspect newly failed cases by severity and cohort. Keep timeouts in the denominator. |
| Was refusal appropriate? | Unsafe answers / prohibited requests, and unnecessary refusals / answerable requests | Check both rates. Blanket refusal can suppress one while worsening the other. |
| Can fallback cope? | Manual referrals versus qualified slots per window, plus waiting time | Count total referrals including retries and timeouts. Reduce exposure before the queue exceeds capacity. |
| Can we afford it? | Total service, retry, review and correction cost / accepted outcomes | Compare like windows and report missing bills. Track end-to-end p95 latency and timeout rate separately. |

[Work the 20-file example](../FIELD_GUIDE.md#try-a-runtime-decision). A draft accepted by a reviewer can still violate policy. Review the failure separately from the acceptance count.

## Release in stages

[Work through a canary hidden by the overall rate](release.md#choose-how-much-to-expose)

Run a candidate in shadow mode on permitted inputs with customer responses and writes disabled. Compare it with the current path. Shadow traffic still consumes resources and can expose data. Use synthetic replay instead when duplication is outside the approved scope.

For a limited live rollout, assign a stable cohort and keep a comparable control. Choose a minimum observation window, review capacity, cost limit and stop rule before exposure. Monitor by version and cohort. One confirmed prohibited action should stop the affected path in this example. If latency rises, split time across retrieval, model, tools and review before changing the model.

Increase exposure only when the observation window covers delayed corrections and the fallback still has capacity. Otherwise keep the current scope or revert. The [Google SRE Workbook on canary releases](https://sre.google/workbook/canarying-releases/) explains how to select a comparison population. The lab’s [team pins](../skills.py) illustrate scope, without routing traffic.

## Respond to a failure

[Compare two lookups with a blind retry](release.md#recover-after-a-timeout)

First identify what changed. A coding assistant can introduce a defect that persists after the assistant is disabled. A runtime model can regress without a new application build.

| Symptom | Inspect first | Contain and verify |
| --- | --- | --- |
| Imports fail at 100 rows | Deployed code and approved boundary | Restore the reviewed comparison. Replay 99, 100 and 101 through the affected endpoint. |
| Advice changes on unchanged code | Model, prompt, policy edition and retrieved material | Switch to the approved template. Recheck the failed case, a nearby valid case and permissions. |
| Release times out after a rollback | Job, team, digest, receiver history, charges and current pins | [Reconcile before retrying](../recovery.py). Preserve the later rollback and verify the unaffected team. |

The incident lead owns containment and notification under the organization’s procedure. Preserve restricted evidence, identify affected users and reconcile prior effects. The service owner tests restoration and the release owner checks fresh authority before resuming. Add a regression for the observed failure and keep a separate unseen evaluation set.

## Assign ownership

[Separate policy authority from local decisions](adoption.md#set-the-decision-rights)

| Decision | Team | Enterprise or shared platform |
| --- | --- | --- |
| Scope and data | Name the workflow, allowed inputs, reviewer and fallback | Define permitted providers, data classes, retention and access boundaries |
| Execution | Own the repository, tests, pin and on-call response | Enforce baseline controls, credential isolation and revocation across queues |
| Exception | State the exact task, risk, compensating check and expiry | Assign an independent authority and record what cannot be waived |
| Adoption | Report outcomes, missed cases, review load and costs | Compare like cohorts, fund capacity and stop unsafe shared versions |

A small team can start with one checklist and an independent reviewer. Centralize a check when multiple teams apply it inconsistently or shared credentials create wider risk. Keep local acceptance rules with the people who understand the work. [Test a pinned job against a revoked version](../FIELD_GUIDE.md#choose-controls-for-the-risk) before assuming a local override is safe.

## Decide whether to expand

[Calculate when the next window covers setup costs](adoption.md#price-the-next-window)

Train reviewers on one known failure and one valid control. Measure qualified review capacity before increasing submissions. Compare the same eligible work under a common acceptance rule, including fallback, rework and incidents. Account separately for setup and training when estimating the next window.

[Split the pooled result](../FIELD_GUIDE.md#which-teams-can-expand), then [change one bill](../FIELD_GUIDE.md#try-a-changed-condition). If a team loses outcomes, keep that team out of expansion even when aggregate cost falls. If a cost is missing, name its owner and keep the decision open. Record who can authorize another trial and the evidence that would reverse the recommendation.

[Complete the team decision record](../FIELD_GUIDE.md#team-decision-record) · [Return to the first run](../README.md#run-a-two-team-rollout)
