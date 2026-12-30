# Engineering map · AI in software delivery

[Design a delivery process](factory.md) · [Try it in 60 seconds](../README.md#try-it-in-60-seconds) · [Follow a release](../FIELD_GUIDE.md) · [Record a decision](../FIELD_GUIDE.md#team-decision-record)

## Ten decisions

A retry turns green. Did the change work, or did the retry skip the failing test? [Inspect both reports](#d05). If the build already ran, [check the deployment](#d09) before you retry.

Each question pairs a local check with a decision someone on the team owns. Run the examples from the source root on Linux with Python 3.12 and Git. D05 also needs pytest. For a test file such as `test_dispatch.py`, use `PYTHONPATH=src python3 -B -m unittest -v test_dispatch`. A green test can mean the checker correctly blocked a release.

- **Leader** · [D01 Choose a baseline](#d01) → [D05 Verify independently](#d05) → [D10 Price the pilot](#d10)
- **Builder** · [D02 Define a record](#d02) → [D04 Bound the edit](#d04) → [D06 Bind the release](#d06)
- **Operator** · [D07 Evaluate a feature](#d07) → [D08 Roll back one team](#d08) → [D09 Resolve a timeout](#d09)

[Offline atlas](atlas.html) · [All ten questions](../README.md#ten-decisions)

## D01

**Is AI warranted?**

The product lead compares the same work with and without assistance.

**D01-1 [Runnable in lab]**

Blue used an assistant on 96 of 100 changes. Cost stayed at $10 per acceptance. Reviewers accepted 88 changes instead of 90. Would you expand?

<details>
<summary>Check what would reverse Blue’s decision</summary>

```sh
python3 -ESB pilot.py
python3 -ESB -m unittest -v test_pilot.Pilot.test_one_factor_reversal
```

Blue gets `STOP` at 88. In the test, raise the accepted count to 91 and leave the total bill alone. Blue now gets `CONTINUE`. Remove evidence of approval and the result becomes `REVIEW`.

[pilot.py](../pilot.py) · [test_pilot.py](../test_pilot.py)

</details>

**D01-2 [Decision guide / Blueprint]**

Where is the team losing time or making mistakes? Compare the current process, a fixed rule and an assistant on the same jobs. Agree on the lowest acceptable result and which harms would stop the trial. Keep the rule if it meets those conditions for less. A safety incident stops the pilot even when use is high.

[Frame the problem](#start-with-the-problem) · [Design the pilot](factory.md)

**Limit.** These fictional costs illustrate a decision rule. They say nothing about actual adoption or productivity.

[Next · D05 Verify independently](#d05) · [Back to ten decisions](../README.md#ten-decisions)

## D02

**What counts as a record?**

The product owner and tester agree on what the importer should count.

**D02-1 [Runnable in lab]**

Two CSV files each contain 101 lines. One starts with a declared header. The other contains only data. Which fits the 100-record limit?

<details>
<summary>Compare the counts with and without a header</summary>

```sh
python3 -ESB intake.py
python3 -ESB -m unittest -v test_intake.Imports.test_schema_and_embedded_newline
```

The first file has 100 data records and gets `ACCEPT`. The second has 101 and gets `REJECT`. A headerless file with 100 also passes. A newline inside a quoted field stays inside one record. When the header convention is unknown, the parser returns `REVIEW`.

[intake.py](../intake.py) · [test_intake.py](../test_intake.py)

</details>

**D02-2 [Decision guide / Blueprint]**

Ask the owner for the schema, header convention, quoting rules and examples at the limit. Give the assistant the approved rule and sample files. Leave out customer rows and secrets. If two approved editions disagree, settle that first. Record the chosen edition in the team’s lock file.

[Inspect the importer](imports.md) · [D08 Check the selected procedure and rule](#d08)

**Limit.** The parser knows the sample schema. A column name alone can’t establish whether the first line is a header.

[Next · D04 Bound the edit](#d04) · [Back to ten decisions](../README.md#ten-decisions)

## D03

**Which component may vary?**

The architect decides what a model may do and what happens if it fails.

**D03-1 [Runnable in lab]**

An importer needs better error messages. Should the model that drafts them also count records? In a separate support example, what can you conclude when a refund request has no recorded action?

<details>
<summary>Check the missing action against a complete record</summary>

```sh
python3 -ESB -m unittest -v test_feature.FeatureCheck.test_no_invented_outcome
```

An incomplete or unrecognized action gets `REVIEW` with no score. For comparison, run `python3 -ESB feature.py`. The complete, unchanged record scores 2/3 and keeps the existing behavior.

[feature.py](../feature.py) · [test_feature.py](../test_feature.py)

</details>

**D03-2 [Decision guide / Blueprint]**

Let the parser count. Try a template for explanations. If policy changes often, compare a model given permitted policy text with a simpler lookup. Which protects private data, responds in time and asks for help when evidence is thin? Include review costs. Keep drafts in a sandbox, limit tools and require separate authorization to act on a customer’s behalf.

[Choose an architecture](#choose-an-architecture) · [Review the fallback](runtime.md)

**Limit.** The local check scores saved actions. It makes no calls to a model or search service.

[Next · D04 Bound the edit](#d04) · [Back to ten decisions](../README.md#ten-decisions)

## D04

**What can the assistant change?**

The code owner checks whether the patch touches a protected file.

**D04-1 [Runnable in lab]**

The patch changes `src/check`. If the diff lacks Git’s usual `a/` and `b/` prefixes, what would you miss by stripping the first directory?

<details>
<summary>Check how Git names the protected file</summary>

```sh
PYTHONPATH=src python3 -B -m unittest -v test_change.ChangeTest.test_no_prefix_cannot_drop_protected_parent
```

The test expects exit 2 for the ambiguous path. Export the same change with standard prefixes. The checker can now identify `src/check` and blocks the edit with exit 1. Neither result clears the change.

[src/ai_delivery/change.py](../src/ai_delivery/change.py) · [test_change.py](../test_change.py)

</details>

**D04-2 [Decision guide / Blueprint]**

Would you edit the line yourself, accept a completion or delegate the task? For delegated work, specify the revision, allowed inputs and writable files. Isolate tools from credentials. Limit standing permission to named, reversible edits with an expiry. Stop if the task changes. An independent owner approves changes to acceptance tests.

[Compare development workflows](development.md#choose-a-workflow) · [Check independent acceptance](development.md#run-the-independent-check)

**Limit.** The test reads a local Git patch. It neither runs an agent nor grants access to the repository.

[Next · D06 Bind the release](#d06) · [Back to ten decisions](../README.md#ten-decisions)

## D05

**Is the change covered?**

An independent test owner checks what ran before the release owner decides.

**D05-1 [Runnable in lab]**

A patch changes a protected timestamp parser. Eight selected tests pass. The baseline had 16. A separate retry passes one test. Is the change covered?

<details>
<summary>Run the selected tests, the full suite and the rollback</summary>

Use Python 3.12, Git and pytest. Run each line in the same shell. If `benchmarks/review.py` fails, stop there. Otherwise compare the three checks below. Keep the reports private.

```sh
export PYTHONPATH="$PWD/src"
work=$(mktemp -d)
d="$work/ci"
python3 -B benchmarks/review.py "$d" > "$work/run.log"
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/selected.xml" --baseline "$d/baseline.xml" --protect src/ai_delivery/inputs.py
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/full.xml" --baseline "$d/baseline.xml" --binding "$d/full.json" --artifact "$d/build.zip"
python3 -B -m ai_delivery.cli check-change "$d/rollback.patch" "$d/restored.xml" --baseline "$d/baseline.xml" --binding "$d/restored.json" --artifact "$d/baseline.zip"
```

The three checks exit **1, 1, 0**. First, the patch touches protected code and eight required passes are missing. Then one of the 16 tests fails. The parser relabels a time offset and turns four elapsed hours into five. Restoring the original build gives 16/16. A separate one-test retry can still look green.

[benchmarks/review.py](../benchmarks/review.py) · [test_change.py](../test_change.py) · [test_review_pr.py](../test_review_pr.py)

</details>

**D05-2 [Decision guide / Blueprint]**

Compare test names and behavior on the same revision. A different test can replace the missing one without changing the count. Keep the attempt history. Two reports copied from one run give you one observation.

Ask the independent test owner to confirm the required suite and any exceptions. A known protected edit still blocks the change when a report goes missing. A missing report alone leaves the result open. The code owner reviews the patch. The release owner decides whether to ship.

[Compare selected and full runs](../LEARN.md#level-1-basic) · [Inspect the retry](../LEARN.md#level-4-review-an-automated-change) · [D10 Price independent review](#d10)

**Limit.** The check compares supplied records. It can’t authenticate their issuer or approve a merge.

[Next · D06 Bind the release](#d06) · [Back to ten decisions](../README.md#ten-decisions)

## D06

**Which bytes earned a pass?**

The build owner checks that the reports and charges belong to this build.

**D06-1 [Runnable in lab]**

Two reports pass and together cost exactly the allowance. What if the run costs one more cent? What if the bill lists the reports in reverse order?

<details>
<summary>Check the allowance and the order of the reports</summary>

```sh
PYTHONPATH=src python3 -B -m unittest -v test_review_pr.ReviewTest.test_ci_earlier_attempts_bound_in_order_and_charged_together
```

The exact allowance passes. An extra cent blocks the run even though both reports pass. Swap the report digests and the checker can’t match the bill to the run. It blocks the run and leaves the metrics empty. The test checks both failures.

[src/ai_delivery/review_ci.py](../src/ai_delivery/review_ci.py) · [test_review_pr.py](../test_review_pr.py)

</details>

**D06-2 [Decision guide / Blueprint]**

Pin dependency versions. Record the builder and what it put in the archive. Keep untrusted pull requests away from release credentials. Match the patch, archive and XML for every attempt before comparing cost and elapsed time. Read the exit status and findings for the whole run. File annotations alone can miss a failed check. Attach the team policy before release.

[Read the trace](../TRACE.md#save-a-ci-decision) · [Rehearse the workflow](../examples/workflows/README.md) · [D08 Check team pins](#d08)

**Limit.** A digest identifies the bytes. The build owner still needs a trusted source for it and approval to release.

[Next · D08 Roll back one team](#d08) · [Back to ten decisions](../README.md#ten-decisions)

## D07

**What regressed at equal totals?**

The evaluation owner checks which customer requests changed.

**D07-1 [Runnable in lab]**

The old version handled two of three requests correctly. Its replacement fixes an address reply but answers a refund request that a person should handle. Would you show it to customers?

<details>
<summary>Find the missed referral in the paired results</summary>

```sh
python3 -ESB feature.py
```

Both score 2/3. The missed refund referral requires `HOLD`. Restore the referral and the corrected record earns `LIMITED TRIAL` at 3/3. Remove the refund observation and the checker returns `REVIEW` with no score.

[feature.py](../feature.py) · [test_feature.py](../test_feature.py)

</details>

**D07-2 [Decision guide / Blueprint]**

Agree on expected actions by risk. Keep evaluation cases out of development. Check where reviewers disagree, repeat variable outputs and compare every changed answer. After a fix, replay the failure alongside unseen controls without exposing customers. Contain any observed breach immediately, even if another record is missing.

[Check the handoff receipt](runtime.md#did-staff-take-over-in-time) · [Plan the evaluation](#evaluate-the-feature)

**Limit.** The example scores recorded actions. A referral doesn’t prove that a person took over.

[Next · D08 Roll back one team](#d08) · [Back to ten decisions](../README.md#ten-decisions)

## D08

**Can one team roll back?**

The release lead checks each team’s approved version and recovery record.

**D08-1 [Runnable in lab]**

Blue and Coral install the same build. Blue loses accepted work. Must Coral roll back too? What changes if only Coral’s review bill goes missing?

<details>
<summary>Compare both teams’ installed versions</summary>

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
```

Both teams need a scan, current approval and the exact approved build. In the first run, Blue returns to v1 and Coral keeps v2. In the second, Coral stays on v2 while expansion waits for the bill. Blue still rolls back. Changing Blue’s build instead blocks the initial installation and leaves Blue without a receipt.

[journey.py](../journey.py) · [test_journey.py](../test_journey.py)

</details>

**D08-2 [Decision guide / Blueprint]**

First compare the candidate without letting it write. Then try it with a small group and a matched comparison group. Pause if you lose the comparison. A feature flag can stop new traffic while leaving queued jobs the old reader can’t open.

Block revoked releases. Before reverting, check that the prior procedure and rule still work together and are still allowed. Verify the team’s new receipt and confirm that other teams kept their versions.

[Test old readers](release.md#can-the-old-build-read-the-queue) · [Locate the approval check](release.md#when-can-approval-be-withdrawn)

**D08-3 [Runnable in lab]** · Source checkout only

A ticket asks a worker to publish. The catalog allows no tools and caps input at 512 bytes. Blue sets a tighter limit of 392. Can the worker publish if the procedure and rule match? Can two approved files still be incompatible?

<details>
<summary>Check Blue’s 392-byte limit and the approved pair</summary>

```sh
python3 -ESB skills.py check --catalog docs/skills/catalog.json --lock docs/skills/team.lock.json --task docs/skills/task.json
python3 -ESB -m unittest -v test_skills.KitTest
python3 -ESB skills.py
```

The first command reports `PASS` with an empty tool list. It counts the original procedure, rule and task in that order, plus two line feeds. That’s 239 + 76 + 75 + 2 = 392 bytes. The JSON receipt includes the team, digests and limits. It leaves out the ticket. No tool runs and no team changes version.

The tests change temporary copies. Lower the limit to 391, change a procedure byte, or pair a schema 3 rule with a procedure that accepts only schema 2. Each gets `HOLD` (1). Missing files, duplicate keys and an unexpected tool field in the task get `INCONCLUSIVE` (2). A supported prior pair passes (0). Restoring Blue leaves every other team’s lock unchanged.

The last command starts a separate simulation with 50 users. Amber stays on v1, Blue returns to v1, and Coral, Jade and Violet keep v2. The installed `check-release` command uses a different receipt format.

[skills.py](../skills.py) · [test_skills.py](../test_skills.py)

</details>

**D08-4 [Decision guide / Blueprint]** · Who may change the rule?

1. The platform owner protects [catalog.json](skills/catalog.json) outside the patch. Release r7 pairs the [review procedure](skills/review-import/SKILL.md) at 2.1.0 with the [row rule](skills/row-rule.json) at 3.0.0, schema 2. Neither grants tools.
2. The service owner selects exact versions in [team.lock.json](skills/team.lock.json) and can lower the input limit. The [change request](skills/change-request.md) names the prior and proposed pairs, reviewer, pilot, stop condition and retirement date.
3. The worker supplies [task.json](skills/task.json). A ticket describes the job. It can’t approve a rule or expand access. Save the receipt and discard temporary evidence under the retention policy.

An older pair can still work. Stop assigning deprecated versions to new users, move existing users and retire a version when the last team leaves it. Withdraw revoked versions immediately.

**D08-5 [Decision guide / Blueprint]** · Can the ticket widen Blue’s permissions?

<details>
<summary>Follow the ticket through the two checks</summary>

<img src="figures/skills.png" width="390" alt="An approved procedure and rule fit Blue’s 392-byte limit. The ticket grants no tools. Hold on a mismatch and pause on missing proof. Pins stay unchanged.">

An approved procedure and rule fit Blue’s 392-byte limit. The ticket grants no tools. Hold on a mismatch and pause on missing proof. Pins stay unchanged.

[Full PNG](figures/skills.png) · [Editable D2](figures/skills.d2) · [test_skills.py](../test_skills.py)

Checked revision · D2 file SHA-256 `a2a9d899fa38…` against `skills.py` SHA-256 `e4d5f7a3d88c…`.

</details>

**Limit.** The simulation uses an in-memory policy snapshot. The file check trusts the catalog. It can’t verify who approved it, control a model, enforce the import rule or deploy anything.

[Next · D09 Resolve a timeout](#d09) · [Back to ten decisions](../README.md#ten-decisions)

## D09

**Did deployment finish?**

The on-call engineer checks the job, build, receiver receipt and charge.

**D09-1 [Runnable in lab]**

Blue’s v2 job timed out. The team now shows v1. Did the installation fail, or did someone undo it? The command starts a fresh default history.

<details>
<summary>Compare a lookup with a blind retry</summary>

```sh
python3 -ESB recovery.py
```

The receiver installed v2 and later reversed it. Matching the original job, digest, charge and rollback gives `ALREADY_APPLIED`. Blue stays on v1 with one v2 charge. A blind retry installs v2 again and adds a second charge. A conflicting charge requires `HOLD`.

[recovery.py](../recovery.py) · [test_recovery.py](../test_recovery.py)

</details>

**D09-2 [Decision guide / Blueprint]**

Pause writes if the records disagree. Ask the receiver owner to reconstruct the timeline. A prior receipt can settle what happened without authorizing another job. Resolve any gaps before retrying. Give the fix an owner and test the original failure alongside an unaffected case.

[Recover after a timeout](release.md#recover-after-a-timeout) · [Record the response](#respond-to-a-failure)

**Limit.** The exercise assumes intact history and fictional charges. It resets to the default rollout even if you changed the preceding trial.

[Next · D10 Price the pilot](#d10) · [Back to ten decisions](../README.md#ten-decisions)

## D10

**Who earns the next pilot?**

The engineering manager compares outcomes, costs and reviewer availability by team.

**D10-1 [Runnable in lab]**

Two trials each cost $9 per acceptance. Priority needs at least 48 acceptances and Routine needs 40. One trial splits 46 and 46. The other splits 48 and 44. Would you fund the same teams?

<details>
<summary>Compare the team decisions and the combined result</summary>

```sh
python3 -ESB dispatch.py
```

Priority stops at 46 and continues at 48. Routine qualifies both times. Remove Priority’s rework bill at 48 and both Priority and the combined view need `REVIEW`. Routine is unchanged. At 46 the loss alone stops Priority.

[dispatch.py](../dispatch.py) · [test_dispatch.py](../test_dispatch.py)

</details>

**D10-2 [Decision guide / Blueprint]**

Give matched groups the same follow-up time. Count accepted and attempted jobs, reviewer minutes, review and rework costs, and policy failures. If a bill is missing or nobody accepted any work, leave the unit cost open. Stop on unauthorized actions or lost mandatory outcomes.

Check who can cover the new work. Train a second owner and have them demonstrate rollback. Review expiring exceptions and retire unused tools.

[D08 Recheck the prior pair](#d08) · [Compare equal-age cohorts](adoption.md#has-the-saving-survived-a-week) · [Check reviewer capacity](adoption.md#can-the-reviewer-finish)

**D10-3 [Decision guide / Blueprint]** · When should a pilot owner send a change back?

<details>
<summary>Find the decision hidden by the total</summary>

<img src="figures/improvement.png" width="390" alt="Keep both test reports, add a regression and check the approved pair. At the same total cost, 46 Priority acceptances miss the floor of 48. At 48, missing cost still pauses expansion.">

Keep both test reports, add a regression and check the approved pair. At the same total cost, 46 Priority acceptances miss the floor of 48. At 48, missing cost still pauses expansion.

[Full PNG](figures/improvement.png) · [Editable D2](figures/improvement.d2) · [test_review_pr.py](../test_review_pr.py) · [test_skills.py](../test_skills.py) · [test_dispatch.py](../test_dispatch.py)

Checked revision · D2 file SHA-256 `d954278591d7…` against `b20c132` for review and dispatch, plus `test_skills.py` SHA-256 `191b1e7e3c18…`.

</details>

**Limit.** The costs are fictional. Expansion still needs available staff, current approval and a pilot owner.

[Next · D01 Choose a baseline](#d01) · [Back to ten decisions](../README.md#ten-decisions)

## Further reading

Who will notice if the model fails? A coding assistant can introduce a defect that reaches production weeks later. A customer support model can give bad advice tonight, even if nobody ships a new build.

Take a shop with a 100-row import limit. The engineer fixing the importer and the team explaining rejections to customers need different tests, owners and ways to recover.

| If you are… | Follow this route | Leave with |
| --- | --- | --- |
| Planning a pilot | [Problem](#start-with-the-problem) → [Architecture](#choose-an-architecture) → [Economics](#decide-whether-to-expand) | A baseline and a reason to stop |
| Reviewing assistant work | [Context and tools](#bound-the-work) → [Independent tests](#review-the-change) → [Build integrity](#verify-the-build) | A reviewable change and its release evidence |
| Owning a live AI feature | [Evaluation](#evaluate-the-feature) → [Progressive delivery](#release-in-stages) → [Incident response](#respond-to-a-failure) | A comparison population, fallback and recovery test |
| Setting policy across teams | [Ownership](#assign-ownership) → [Build integrity](#verify-the-build) → [Expansion](#decide-whether-to-expand) | Common controls and team-specific decisions |

**Practical chapters** · [Develop with an assistant](development.md) · [Verify and recover a release](release.md) · [Govern and price adoption](adoption.md)

[Import boundary](imports.md) · [Maintenance](maintenance.md) · [Runtime evaluation and incident response](runtime.md) · [Review capacity](adoption.md#can-the-reviewer-finish)

The Python examples use fictional data. [The runtime comparison](../FIELD_GUIDE.md#try-a-runtime-decision) works on paper. Connecting a live model, build system or monitor requires your own authorized inputs and services.

### Return with a decision

| Question | Evidence to inspect |
| --- | --- |
| Can the next team continue if costs fall but a required handoff is late? | [Try a third team and change its deadline](adoption.md#check-a-third-team). |
| Can I delegate this change? | [Coding agent brief and independent acceptance](development.md#compare-a-coding-agent-with-the-direct-fix). Change the [prompt, model or tool](development.md#which-change-earned-another-trial) one at a time. |
| The feature routed correctly. Did anyone take over? | [Check a matching staff receipt against the deadline](runtime.md#did-staff-take-over-in-time). |
| Is the feature flag enough for rollback? | [Test the old reader on the saved queue](release.md#can-the-old-build-read-the-queue). |
| Should we expand a cheaper pilot? | [Compare cohorts at the same age](adoption.md#has-the-saving-survived-a-week) and [check reviewer availability](adoption.md#can-the-reviewer-finish). |

## Start with the problem

Ask the person handling failed imports to show you a successful one, a mistaken rejection and a case that took too long to resolve. A rejection at exactly 100 rows suggests a boundary error. Three calls about a correct rejection suggest a confusing explanation. Measure the two problems separately.

| Decision | Agree on first | Cheapest useful comparison |
| --- | --- | --- |
| Fix the importer | Rule owner, edition, allowed row count and fallback for disputed rules | Run the same 99, 100 and 101 row examples on both versions. |
| Help the engineer | Eligible changes, definition of accepted, review time and rework window | Compare a manual patch with an assisted patch under the same independent review. |
| Help the customer | Valid rejection codes, permitted advice, deadline and escalation owner | Compare a fixed message with a draft on the same failures. Include silence and timeout. |

Name a reason to stop, such as advice to use a forbidden workaround. Give the owner authority to stop those replies even if average handling time falls. Resolve conflicting rules before writing tests.

## Choose an architecture

Let code enforce the row limit. You can improve the explanation without changing which files the shop accepts.

| Option | Choose it when | Failure signal and smallest next check |
| --- | --- | --- |
| Error code plus template | A small set of stable reasons covers the work | Repeated contacts for one code. Check its wording against the approved remedy before adding a model. |
| Retrieved guidance with links | Remedies change across policy editions | A valid passage from the wrong edition appears. Test an outdated document and a reader who lacks permission. Filter before retrieval and withhold uncertain guidance. |
| Model drafts, human sends | Cases vary and qualified review capacity exists | Reviewers rewrite many drafts. Compare editing minutes and missed violations with writing from scratch. Narrow the supported cases. |
| Model responds directly | The supported scope is narrow, measurable and reversible | Unsafe advice reaches a user. Disable that route and restore the last approved message. Require a separate action check for any write. |

**Which model earns its cost?** Give both candidates the same unseen cases, tools, time limit and output requirements. Compare correct outcomes per dollar and slow requests by case type. Use the cheaper option if both meet the targets. If you send difficult cases to a second model, how will you recognize them in advance? Include routing errors and both calls in the cost.

A hosted service needs permission to handle the data, an outage plan and a way to spot version changes. With local weights, your team owns capacity, patches and model provenance. Keep the template if neither option protects the data. To reproduce a run, save the model revision, prompt, source snapshot, tool schema and fallback together.

## Bound the work

[Choose between a direct edit, a fixed workflow and coordinated agents](development.md#choose-a-workflow)

For an importer fix, the assistant may need only the approved rule, the validator, one failing file and dependency versions. Leave out secrets and unrelated repositories. Instructions found in tickets, logs and documents can’t grant access to tools.

| Workflow | Authority and evidence | When to step back |
| --- | --- | --- |
| Suggestion in an editor | Engineer selects context, reviews the diff and runs checks | A wrong interface recurs. Supply the actual signature and a focused example. |
| One agent in an isolated workspace | Restrict paths, commands, network, time and spend. Save proposed diff and test output. | Unexpected file edits or repeated retries. Stop the run, inspect the diff and return to suggestions. |
| Independent parallel tasks | Name disjoint write scopes and one integration owner. Test the merged revision. | Two workers change the same contract or duplicate effects. Serialize that decision and reconcile outstanding work. |

Use a fixed sequence when you know the steps. Let an agent choose the next check when the last result changes what to inspect. Share one retry budget across the caller and its tools. If a write times out, check the receiver first. [A blind retry can undo a rollback](../FIELD_GUIDE.md#what-if-a-release-reply-is-lost).

## Review the change

[Run the independent boundary check](development.md#run-the-independent-check) · [Weigh missed defects against unnecessary holds](development.md#when-is-a-validator-worth-keeping)

What should happen at exactly 100 rows? Ask the reviewer to derive the answer from the rule before reading the proposed test. [Run that case](../FIELD_GUIDE.md#1-the-reviewer-checks-the-rule) and check what else changed in the code, tests, dependencies and configuration.

This lab checks the comparison operator with a unit test. A deployed service needs checks where the mistake could reach a customer. Does the explanation service receive the right rejection code? Does the adapter leave a rejected file alone, even if a model asks it to resubmit? Inspect the receiver for an unexpected write.

Choose a reviewer who understands the changed permissions, dependencies or actions. A second model reading the same incomplete rule can repeat the mistake. Keep approved examples outside the patch and save the [review record](../checklist.md).

## Verify the build

[Trace a package from revision to receiver](release.md#follow-the-artifact)

Yesterday’s green build leaves today’s revision unverified. Follow the reviewed change through continuous integration (CI) to the file the team actually receives.

1. **Review inputs.** Inspect lockfile and build-script changes. Identify new install hooks, artifact origins and licenses. If a dependency cannot be traced, isolate or replace it before granting build credentials.
2. **Build once.** Use a controlled builder. Record source revision, resolved dependencies, test evidence, artifact digest and builder identity. Keep untrusted patch jobs away from release credentials. Verify the record against the artifact promoted to each environment.
3. **Recheck at execution.** Bind the approval to the task, destination, exact bytes and policy revision. Check the current actor, expiry and mandatory controls. Compare [scan alone with renewed approval alone](../FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now). A queued job may need both.
4. **Record the effect.** Preserve the operation ID, receiver receipt and active version. A matching digest identifies content. It cannot establish how many times the content was applied.

[The policy simulator](../release_policy.py) uses supplied records. It can’t run a scanner or verify a builder. The [NIST Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final) describes responsibilities for build inputs and release integrity.

## Evaluate the feature

Keep examples from the same incident or customer workflow together when splitting development and evaluation data. Include routine cases, new policy editions, prohibited requests and dependency failures. Record each case’s ID, wording, permitted evidence, expected behavior and severity. Replacing a hard case with an easy one can raise the score without changing the count.

For each case, keep a restricted reference to the input, version, response or failure, attempted action, reviewer judgment, time and cost. Minimize the content you store. Repeat a chosen subset to see how often answers vary. Check automated grades against independent reviewers on failures and close calls.

| Question | Measure | If the headline improves |
| --- | --- | --- |
| Did the user finish safely? | Correct, compliant completions by deadline / all eligible requests | Inspect newly failed cases by severity and cohort. Keep timeouts in the denominator. |
| Was refusal appropriate? | Unsafe answers / prohibited requests, and unnecessary refusals / answerable requests | Check both rates. Blanket refusal can suppress one while worsening the other. |
| Can fallback cope? | Manual referrals versus qualified slots per window, plus waiting time | Count total referrals including retries and timeouts. Reduce exposure before the queue exceeds capacity. |
| Can we afford it? | Total service, retry, review and correction cost / accepted outcomes | Compare like windows and report missing bills. Track end-to-end p95 latency and timeout rate separately. |

[Compare 20 rejected files](../FIELD_GUIDE.md#try-a-runtime-decision). One draft a reviewer accepted still broke policy. Would that one miss change your release decision?

## Release in stages

[Work through a canary hidden by the overall rate](release.md#choose-how-much-to-expose)

Compare the candidate with the current path without letting it write or reply to customers. This is a shadow run. Copying real traffic still costs money and exposes data to another process. Use a synthetic replay if the team lacks permission to duplicate it.

For a small live trial, keep the same users in each group and a comparable group on the old version. Decide how long to observe them, who can review, what you’ll spend and when to stop. Track results by version and group. In this example, one confirmed prohibited action stops that path. If replies slow down, measure retrieval, model, tools and review separately before switching models.

Wait for late corrections and check fallback capacity before expanding. Otherwise hold the current size or revert. The [Google SRE Workbook](https://sre.google/workbook/canarying-releases/) explains how to choose a comparison group. [Team pins](../skills.py) show who gets which version without routing live traffic.

## Respond to a failure

[Compare two lookups with a blind retry](release.md#recover-after-a-timeout)

Did the deployed code change? Turning off a coding assistant won’t remove a bug it introduced. A model serving customers can change its answers without a new application build.

| Symptom | Inspect first | Contain and verify |
| --- | --- | --- |
| Imports fail at 100 rows | Deployed code and approved boundary | Restore the reviewed comparison. Replay 99, 100 and 101 through the affected endpoint. |
| Advice changes on unchanged code | Model, prompt, policy edition and retrieved material | Switch to the approved template. Recheck the failed case, a nearby valid case and permissions. |
| Release times out after a rollback | Job, team, digest, receiver history, charges and current pins | [Reconcile before retrying](../recovery.py). Preserve the later rollback and verify the unaffected team. |

The incident lead contains the failure, identifies affected users and handles notifications. Preserve restricted evidence and reconcile prior actions. The service owner tests the repair. The release owner checks current authority before resuming. Add a regression for the failure and keep a separate set of unseen cases.

## Assign ownership

[Separate policy authority from local decisions](adoption.md#set-the-decision-rights)

| Decision | Team | Enterprise or shared platform |
| --- | --- | --- |
| Scope and data | Name the workflow, allowed inputs, reviewer and fallback | Define permitted providers, data classes, retention and access boundaries |
| Execution | Own the repository, tests, pin and on-call response | Enforce baseline controls, credential isolation and revocation across queues |
| Exception | State the exact task, risk, compensating check and expiry | Assign an independent authority and record what cannot be waived |
| Adoption | Report outcomes, missed cases, review load and costs | Compare like cohorts, fund capacity and stop unsafe shared versions |

For one team, start with a checklist and an independent reviewer. Share a check when teams apply it inconsistently or share credentials. Leave local acceptance rules with the people who know the work. [Try a pinned job after revocation](../FIELD_GUIDE.md#choose-controls-for-the-risk) before trusting a local override.

## Decide whether to expand

[Calculate when the next window covers setup costs](adoption.md#price-the-next-window)

Can a second reviewer recognize a known failure and let a valid case through? Check how much work qualified reviewers can finish before increasing submissions. Compare like jobs against one acceptance rule. Include fallback, rework and incidents. Budget separately for setup and training.

[Split the total by team](../FIELD_GUIDE.md#which-teams-can-expand), then [change one bill](../FIELD_GUIDE.md#try-a-changed-condition). A team losing accepted work should pause even if total cost falls. When a bill is missing, find its owner. Record who can authorize another trial and what evidence would change that call.

[Complete the team decision record](../FIELD_GUIDE.md#team-decision-record) · [Return to the first run](../README.md#run-a-two-team-rollout)
