# Engineering map · AI in software delivery

[Design an AI factory and plan adoption](factory.md) · [Offline first run](../README.md#run-a-two-team-rollout) · [Worked decisions](../FIELD_GUIDE.md) · [Worksheet](../FIELD_GUIDE.md#team-decision-record)

## Ten decisions

Choose the relevant decision before opening the result. Run commands from the repository root on Linux with Python 3.12 and Git. D05 also needs pytest. For each linked test, use `PYTHONPATH=src python3 -B -m unittest -v test_dispatch` with the corresponding filename stem. The tests pass when the checker makes the expected decision, including an intentional hold.

- **Leader** · [D01 Choose a baseline](#d01) → [D05 Verify independently](#d05) → [D10 Price the pilot](#d10)
- **Builder** · [D02 Define a record](#d02) → [D04 Bound the edit](#d04) → [D06 Bind the release](#d06)
- **Operator** · [D07 Evaluate a feature](#d07) → [D08 Roll back one team](#d08) → [D09 Resolve a timeout](#d09)

[Offline atlas](atlas.html) · [All ten questions](../README.md#ten-decisions)

## D01

**Is AI warranted?**

Matched review windows → product lead → stop, repeat or extend the pilot.

**D01-1 [Runnable in lab]**

Blue uses the assistant on 96 of 100 eligible cases. Both approaches cost $10 per acceptance. Would you expand if completed work fell from 90 to 88?

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB pilot.py
python3 -ESB -m unittest -v test_pilot.Pilot.test_one_factor_reversal
```

Blue gets `STOP` at 88. In the test, change only the assisted count to 91 with the same total cost and it earns `CONTINUE`. Remove evidence of approval and the result becomes `REVIEW`.

[pilot.py](../pilot.py) · [test_pilot.py](../test_pilot.py)

</details>

**D01-2 [Decision guide / Blueprint]**

Name the work that is going wrong. Compare doing nothing, a deterministic fix and assistance on the same cases. Set minimum acceptance and unacceptable harms before collecting results. If a rule meets both requirements at lower cost, keep the rule. Stop a pilot after a safety incident even if usage rises.

[Frame the problem](#start-with-the-problem) · [Design the pilot](factory.md)

**Limit.** These are invented costs. The exercise measures neither adoption nor a causal benefit.

[Next · D05 Verify independently](#d05) · [Back to ten decisions](../README.md#ten-decisions)

## D02

**What counts as a record?**

CSV, header declaration and approved examples → product owner and QA → testable import rule.

**D02-1 [Runnable in lab]**

Each file has 101 physical lines. One starts with the declared header. The other contains only data. Which clears a 100-record limit?

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB intake.py
python3 -ESB -m unittest -v test_intake.Imports.test_schema_and_embedded_newline
```

The header leaves 100 data records, so the first file gets `ACCEPT`. The second has 101 and gets `REJECT`. A headerless file with 100 passes. A newline inside a quoted field stays inside one record. An unknown header convention needs `REVIEW`.

[intake.py](../intake.py) · [test_intake.py](../test_intake.py)

</details>

**D02-2 [Decision guide / Blueprint]**

Write down the schema, header flag, quoted fields and boundary examples. Give the assistant only approved examples and the applicable rule. Exclude customer rows and secrets. If two approved editions disagree, ask the rule owner before editing. Carry the selected edition into the team lock.

[Inspect the importer](imports.md) · [D08 Check the selected procedure and rule](#d08)

**Limit.** The parser recognizes this fixture’s schema. It cannot infer an owner’s intent from the first line.

[Next · D04 Bound the edit](#d04) · [Back to ten decisions](../README.md#ten-decisions)

## D03

**Which component may vary?**

Parser contract and saved feature actions → architect → component boundary and fallback.

**D03-1 [Runnable in lab]**

A shop wants explanations for rejected files. Should the explainer decide the row count? What can a release check conclude when the refund action was never recorded?

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB -m unittest -v test_feature.FeatureCheck.test_no_invented_outcome
```

The test checks that incomplete or unrecognized actions return `REVIEW` with no score. For the complete control, run `python3 -ESB feature.py`. The stable record scores 2/3 and keeps the existing behavior.

[feature.py](../feature.py) · [test_feature.py](../test_feature.py)

</details>

**D03-2 [Decision guide / Blueprint]**

Let the parser count. First try a local rule for explanations. Compare a hosted model and retrieval restricted to permitted policy text on privacy, delay, cost and justified abstention. Send ambiguous cases to a person. Allow reversible draft edits in a sandbox. List permitted tools explicitly and require separate approval for a customer-facing action.

[Choose an architecture](#choose-an-architecture) · [Review the fallback](runtime.md)

**Limit.** The local rule scores saved actions. No vendor, model or retrieval service runs here.

[Next · D04 Bound the edit](#d04) · [Back to ten decisions](../README.md#ten-decisions)

## D04

**What can the assistant change?**

Proposed Git patch and protected paths → code owner → request a usable patch or hold the edit.

**D04-1 [Runnable in lab]**

The patch changes `src/check`. If a diff omits the usual `a/` and `b/` prefixes, can the reviewer safely skip the first directory?

<details>
<summary>Reveal the check and result</summary>

```sh
PYTHONPATH=src python3 -B -m unittest -v test_change.ChangeTest.test_no_prefix_cannot_drop_protected_parent
```

The test expects exit 2 for the ambiguous form. Export the same change with the standard prefixes and the reviewer can see the protected file. The check holds with exit 1. An unreadable path never grants clearance.

[src/ai_delivery/change.py](../src/ai_delivery/change.py) · [test_change.py](../test_change.py)

</details>

**D04-2 [Decision guide / Blueprint]**

Compare a direct edit, a completion and a bounded coding task. Give the worker a frozen revision, approved context, writable files and a stop rule. Isolate tools from credentials. Let standing permission cover only named reversible edits until expiry. Stop on scope drift. An independent owner approves any change to the acceptance tests.

[Compare development workflows](development.md#choose-a-workflow) · [Check independent acceptance](development.md#run-the-independent-check)

**Limit.** This is a local Git and policy check. It runs no coding agent and grants no repository access.

[Next · D06 Bind the release](#d06) · [Back to ten decisions](../README.md#ten-decisions)

## D05

**Is the change covered?**

Patch, required test identities and build reports → independent test owner → evidence for the release owner.

**D05-1 [Runnable in lab]**

Eight selected tests pass after a protected parser edit. The baseline has 16. Would another green report with the right count suffice? Who can authorize release?

<details>
<summary>Reveal the check and result</summary>

Use a Python 3.12 environment with Git and pytest. Run each line separately in the same shell. Stop if the producer fails. Keep the reports private.

```sh
export PYTHONPATH="$PWD/src"
work=$(mktemp -d)
d="$work/ci"
python3 -B benchmarks/review.py "$d" > "$work/run.log"
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/selected.xml" --baseline "$d/baseline.xml" --protect src/ai_delivery/inputs.py
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/full.xml" --baseline "$d/baseline.xml" --binding "$d/full.json" --artifact "$d/build.zip"
python3 -B -m ai_delivery.cli check-change "$d/rollback.patch" "$d/restored.xml" --baseline "$d/baseline.xml" --binding "$d/restored.json" --artifact "$d/baseline.zip"
```

Expect exits 1, 1, 0. The first check finds the protected edit and eight missing passes. The second finds one failure in 16. Relabeling an offset turns four elapsed hours into five. The restored build passes 16/16. A separate one-test retry may pass while the larger suite still fails.

[benchmarks/review.py](../benchmarks/review.py) · [test_change.py](../test_change.py) · [test_review_pr.py](../test_review_pr.py)

</details>

**D05-2 [Decision guide / Blueprint]**

Give independent reviewers the same frozen revision. Match required test identities and boundary behavior. A replacement test can hide a lost check at the same count. Keep each attempt, but count correlated reports as one source of assurance. A trusted test owner must vouch for the baseline and any exception. Require the code owner’s sign-off and a separate release decision. A known protected edit still holds if the report is missing. A gap alone leaves the check unresolved. Record the missing proof and who can supply it. Stop investigating when another check cannot change the decision.

[Compare selected and full runs](../LEARN.md#level-1-basic) · [Inspect the retry](../LEARN.md#level-4-review-an-automated-change) · [D10 Price independent review](#d10)

**Limit.** The outputs establish consistency with supplied evidence. They cannot authenticate the issuer or authorize a merge.

[Next · D06 Bind the release](#d06) · [Back to ten decisions](../README.md#ten-decisions)

## D06

**Which bytes earned a pass?**

Patch, JUnit XML, archive and per-run costs → build owner → accept or block this build.

**D06-1 [Runnable in lab]**

Two reports pass and the combined cost is exactly at the allowance. Predict what happens after adding one cent or reversing the report order in the cost record.

<details>
<summary>Reveal the check and result</summary>

```sh
PYTHONPATH=src python3 -B -m unittest -v test_review_pr.ReviewTest.test_ci_earlier_attempts_bound_in_order_and_charged_together
```

At the allowance the check passes. Adding one cent holds the run even with two passing reports. Swapping the ordered report digests produces a binding failure and leaves the metrics empty. The test verifies both holds.

[src/ai_delivery/review_ci.py](../src/ai_delivery/review_ci.py) · [test_review_pr.py](../test_review_pr.py)

</details>

**D06-2 [Decision guide / Blueprint]**

Pin the dependencies, inventory the build and verify who produced it. Isolate untrusted pull requests. Check the patch, archive, XML and all attempts together against cost and elapsed-time limits. Require the exit status and run-level findings as well as file annotations. Attach the exact team policy before release.

[Read the trace](../TRACE.md#save-a-ci-decision) · [Rehearse the workflow](../examples/workflows/README.md) · [D08 Check team pins](#d08)

**Limit.** A digest binds bytes. The build owner still needs a trusted source for the digest and a release approval.

[Next · D08 Roll back one team](#d08) · [Back to ten decisions](../README.md#ten-decisions)

## D07

**What regressed at equal totals?**

Paired feature actions and required referrals → evaluation owner → hold or limit the trial.

**D07-1 [Runnable in lab]**

The old version handles two of three cases correctly. The new one fixes an address question but answers a refund request that requires a person. Would you expose it to customers?

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB feature.py
```

Both score 2/3. The refund loss requires `HOLD`, even with the address gain. Replace the refund action with a referral and the corrected record earns `LIMITED TRIAL` at 3/3. With no refund capture, `REVIEW` leaves the score unknown.

[feature.py](../feature.py) · [test_feature.py](../test_feature.py)

</details>

**D07-2 [Decision guide / Blueprint]**

Freeze labels and group cases by risk. Compare changed answers, repeat variable outputs, rule out leakage from the test set and check whether human reviewers agree. Replay one failure and held-out controls after varying one factor. Test in shadow mode before exposing users. Contain any observed policy breach even when a different observation is missing.

[Check the handoff receipt](runtime.md#did-staff-take-over-in-time) · [Plan the evaluation](#evaluate-the-feature)

**Limit.** These are saved actions. There is no live inference. A referral alone cannot show that a person took over.

[Next · D08 Roll back one team](#d08) · [Back to ten decisions](../README.md#ten-decisions)

## D08

**Can one team roll back?**

Approved versions, team policy and observed outcomes → release lead → one team’s rollback record.

**D08-1 [Runnable in lab]**

Blue and Coral apply the same reviewed build. Blue loses accepted work. Must Coral revert too? Predict what changes if only Coral’s review bill is missing.

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
```

For unchanged approved bytes, both teams need the current approval and scan. Blue returns to v1. Coral continues on v2. In the second run, Coral stays on v2 with expansion paused for the missing bill. Blue still rolls back. Changing Blue’s build instead blocks its initial release and leaves it without a receipt.

[journey.py](../journey.py) · [test_journey.py](../test_journey.py)

</details>

**D08-2 [Decision guide / Blueprint]**

Shadow the change without effects, then expose a small matched cohort. Check whether the prior reader can handle the queue. Pause if the control disappears. A feature flag can stop new traffic while leaving unreadable jobs behind. Stop revoked releases immediately. Before reversal, revalidate the whole prior pair and its current authority. Confirm the new receipt for that team and compare peer locks.

[Test old readers](release.md#can-the-old-build-read-the-queue) · [Locate the approval check](release.md#when-can-approval-be-withdrawn)

**D08-3 [Runnable in lab]** · Source checkout only

A ticket asks the worker to publish. The catalog permits no tools and caps input at 512 bytes. Blue sets a limit of 392. Does a matching pair authorize the request? Would separately approved files always fit together?

<details>
<summary>Check the procedure and knowledge snapshot</summary>

```sh
python3 -ESB skills.py check --catalog docs/skills/catalog.json --lock docs/skills/team.lock.json --task docs/skills/task.json
python3 -ESB -m unittest -v test_skills.KitTest
python3 -ESB skills.py
```

Run these from the source checkout. The first command reports `PASS` with an empty tool list. It measures the original procedure, rule and task in that order. Two extra line feeds give 239 + 76 + 75 + 2 = 392 bytes. The JSON receipt carries the team, digests and limits. It omits the ticket. Nothing executes or changes a pin.

The tests use disposable copies. A limit of 391, a changed procedure byte or a separately approved schema 3 rule paired with a procedure accepting only schema 2 produces `HOLD` (1). Missing files, duplicate keys or a task requesting a new tool field give `INCONCLUSIVE` (2). A supported prior pair passes (0). The simulated operator restores only Blue, leaving peer locks byte-identical.

The last command is a separate five-team example for 50 users. Amber stays on v1, Blue returns to v1 and Coral, Jade and Violet keep v2. The installed CLI’s `check-release` command has its own receipt format.

[skills.py](../skills.py) · [test_skills.py](../test_skills.py)

</details>

**D08-4 [Decision guide / Blueprint]** · Who may change the rule?

1. The platform owner protects [catalog.json](skills/catalog.json) outside the proposed change. Release r7 pairs the [review procedure](skills/review-import/SKILL.md) at 2.1.0 with the [row rule](skills/row-rule.json) at 3.0.0, schema 2. Neither grants tools.
2. The service owner selects exact versions in [team.lock.json](skills/team.lock.json). Use the [change request](skills/change-request.md) to name the prior pair, independent reviewer, pilot, stop condition and retirement date. The team may narrow the catalog limit.
3. The worker supplies [task.json](skills/task.json). Treat its ticket as data. Keep the minimal receipt and discard temporary evidence under the retention policy. The task cannot promote a rule.

A supported older pair can be valid. Block new adoption of deprecated versions, move remaining users and retire a version after the last moves. Withdraw revoked versions immediately.

**D08-5 [Decision guide / Blueprint]** · Can the ticket widen Blue’s permissions?

<details>
<summary>Trace the decision</summary>

<img src="figures/skills.png" width="390" alt="An approved procedure and rule fit Blue’s 392-byte limit. The ticket grants no tools. Hold on a mismatch and pause on missing proof. Pins stay unchanged.">

An approved procedure and rule fit Blue’s 392-byte limit. The ticket grants no tools. Hold on a mismatch and pause on missing proof. Pins stay unchanged.

[Full PNG](figures/skills.png) · [Editable D2](figures/skills.d2) · [test_skills.py](../test_skills.py)

Checked revision · D2 file SHA-256 `a2a9d899fa38…` against `skills.py` SHA-256 `e4d5f7a3d88c…`.

</details>

**Limit.** The simulations keep state in memory and use a policy snapshot. The file check trusts the supplied catalog. It cannot authenticate approval, force model behavior, enforce the import rule or change a deployment.

[Next · D09 Resolve a timeout](#d09) · [Back to ten decisions](../README.md#ten-decisions)

## D09

**Did deployment finish?**

Job, build, receiver receipt and charge record → on-call engineer → reconcile or hold.

**D09-1 [Runnable in lab]**

Start a fresh default history. The reply for Blue v2 is missing and Blue now shows v1. Is it safe to resend the v2 job?

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB recovery.py
```

The receiver recorded v2 and the later rollback reversed it. Matching the original job, digest, charge and reversal returns `ALREADY_APPLIED`. Blue stays on v1 with one v2 charge. A blind retry returns Blue to v2 and adds a second charge. A conflicting charge requires `HOLD`.

[recovery.py](../recovery.py) · [test_recovery.py](../test_recovery.py)

</details>

**D09-2 [Decision guide / Blueprint]**

Pause new writes on drift. Reconstruct the incident timeline with the receiver owner. Separate the prior receipt from authority for a new job. If history is uncertain, reconcile before retrying. Assign a repair owner, add a regression and replay the incident with one changed fact and one unchanged control.

[Recover after a timeout](release.md#recover-after-a-timeout) · [Record the response](#respond-to-a-failure)

**Limit.** The exercise assumes an intact history and fictional charges. It starts again with the default rollout even if you changed the preceding trial.

[Next · D10 Price the pilot](#d10) · [Back to ten decisions](../README.md#ten-decisions)

## D10

**Who earns the next pilot?**

Equal-age cohorts, team floors, costs and reviewer availability → engineering manager → fund, pause or stop by team.

**D10-1 [Runnable in lab]**

Both trials cost 900 cents per accepted case. Priority must retain 48 acceptances and Routine 40. Compare splits of 46 / 46 and 48 / 44. Would you fund the same teams?

<details>
<summary>Reveal the check and result</summary>

```sh
python3 -ESB dispatch.py
```

Priority stops at 46 and continues at 48. Routine clears its floor in both trials. With Priority at 48, remove its rework bill. Priority and the combined view need `REVIEW`, while Routine is unchanged. With 46 acceptances, the loss alone is enough to stop.

[dispatch.py](../dispatch.py) · [test_dispatch.py](../test_dispatch.py)

</details>

**D10-2 [Decision guide / Blueprint]**

Ask the pilot owner to compare matched cohorts after the same follow-up. Include review and rework in total cents. Record accepted versus attempted cases, reviewer minutes per acceptance and policy failures. Leave unknown costs and zero denominators unscored. Stop on unauthorized effects or protected loss. Budget qualified coverage, train a second owner and ask them to demonstrate reversal. Review exception expiry and retire unused tools.

[D08 Recheck the prior pair](#d08) · [Compare equal-age cohorts](adoption.md#has-the-saving-survived-a-week) · [Check reviewer capacity](adoption.md#can-the-reviewer-finish)

**D10-3 [Decision guide / Blueprint]** · When should a pilot owner send a change back?

<details>
<summary>Trace the decision</summary>

<img src="figures/improvement.png" width="390" alt="Keep both test reports, add a regression and check the approved pair. At the same total cost, 46 Priority acceptances miss the floor of 48. At 48, missing cost still pauses expansion.">

Keep both test reports, add a regression and check the approved pair. At the same total cost, 46 Priority acceptances miss the floor of 48. At 48, missing cost still pauses expansion.

[Full PNG](figures/improvement.png) · [Editable D2](figures/improvement.d2) · [test_review_pr.py](../test_review_pr.py) · [test_skills.py](../test_skills.py) · [test_dispatch.py](../test_dispatch.py)

Checked revision · D2 file SHA-256 `d954278591d7…` against `b20c132` for review and dispatch, plus `test_skills.py` SHA-256 `191b1e7e3c18…`.

</details>

**Limit.** The cost example is hypothetical. A favorable result still needs capacity, current approval and a pilot owner.

[Next · D01 Choose a baseline](#d01) · [Back to ten decisions](../README.md#ten-decisions)

## Further reading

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
