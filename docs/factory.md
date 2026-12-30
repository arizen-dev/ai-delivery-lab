# Build an AI software delivery capability

Your first team can draft a patch twice as fast. The second team wants the same setup. What will they need when their first change fails in production?

An **AI software factory** is the shared way teams take a change from request to release and support. A good test is whether the next team can explain a decision and recover on its own.

A coding assistant helps people make software. A feature that calls a model affects users after release. These need separate checks. The code can pass its tests while the model gives a customer the wrong advice.

[Engineering map](map.md) · [Develop with an assistant](development.md) · [Operate a model-backed feature](runtime.md) · [Plan adoption](adoption.md)

## Begin with one value stream

A logistics team updates its validator every time a carrier changes the file format. Follow three changes through that team’s queue. Where did a routine edit wait? Why did another get rejected? Who fixed the third after release? Count time spent clarifying, coding, reviewing, testing and correcting. If the delay is an unclear rule, settle the rule first.

Pick a step someone else can check and undo. An assistant might propose boundary tests from an approved rule, draft a patch in an isolated branch or locate affected callers. Keep the existing manual route as a comparison and a fallback.

## What the factory needs

Check the issue tracker, repository and CI pipeline first. A small team may already have everything in the middle column.

| Capability | First implementation | Evidence and owner |
|---|---|---|
| Demand and requirements | A work item with the user outcome, scope, exclusions and examples of acceptable behavior | Product owner signs off the rule and boundary cases before generation. |
| Context and knowledge | An approved view of source, tests, interface contracts and architecture decisions at one revision | Maintainer identifies which edition governs the change. Review access before retrieving context. |
| Assistant workspace | A branch or temporary checkout with scoped commands, resource limits and a proposed diff | Engineer records the task, tool configuration, actual edits and unanswered questions. |
| Model and tool access | Approved models, data classes, quotas and a fallback path. Begin with existing integrations. | Platform owner can identify the served version, who could call it and what happened when it failed. |
| Independent verification | Protected tests, review of affected callers, integration checks and a known-bad change | Reviewer can demonstrate why the wrong patch fails even when the submitted tests pass. |
| Build and release | A reproducible build tied to source and dependencies, an approval for that artifact, staged exposure and recovery instructions | Release owner verifies what actually ran, where it ran and whether reversal preserves data. |
| Runtime evaluation | For model-backed features, version instructions, tools, model, retrieval and fallback together. Rehearse referral to a person. | Service owner compares intended behavior with delivered outcomes, including refused or unresolved requests. |
| Operations and feedback | Issue-linked traces, incident ownership, a rollback route and a way to turn failures into test cases | On-call lead contains the impact and reconciles pending effects before retrying. |
| Economics and enablement | A ledger of eligible work, qualified review time, spend, corrections and team training | Engineering lead and Finance compare mature outcomes per team and decide what to fund next. |

A reviewer needs the rule version. A release owner needs the reviewed build. Support needs the release ID. Carry those references with the change. A model version alone cannot identify what the team tested.

## Connect the pieces on one change

A carrier adds a header row. The business still allows 100 data records. Now two files with 101 lines can need opposite decisions.

1. **Agree on what counts.** A header plus 100 records passes. Without a header, 101 records fail. Agree on the file dialect and how to identify a header. Run [both examples](imports.md).
2. **Prepare the workspace.** Pin the parser, its callers and the current rule. Give the assistant just enough context to propose a change. Keep protected tests and deployment rights outside its reach.
3. **Challenge the patch.** Inspect the raw input, parser output and validator separately. Subtracting one from every file would admit 101 items without a header. [Would a second validator repeat the mistake?](development.md#when-is-a-validator-worth-keeping) Compare a [direct fix with a coding agent](development.md#compare-a-coding-agent-with-the-direct-fix).
4. **Integrate and release.** Review the actual diff, build once and verify the same artifact in a limited rollout. If the new parser writes a different queue format, [test the old reader](release.md#can-the-old-build-read-the-queue) before relying on a feature flag.
5. **Check the receiver.** Did the intended records arrive once? Match each rejection to the rule and any late correction to its original job. If a model explains errors to customers, test that service [on its own cases](runtime.md#run-a-paired-decision).
6. **Keep the example that caught the error.** Add a new dialect to the independent tests. Update any instructions that left out a condition. Keep the manual fix if it works as reliably with less total effort.

## Introduce it into an organization

Centralize work that teams keep repeating. Each service owner still needs the ability to stop a rollout.

| Situation | What to share | What stays local | Evidence to advance |
|---|---|---|---|
| One team learning | A sample task, approved data boundary, review checklist and fallback | Rule, implementation, acceptance and incident ownership | A second engineer reproduces one change and rejects a plausible bad one. |
| Several teams repeating work | Versioned templates, test runners, a model access policy and cost labels | Domain examples, rollout windows and exceptions | Another team adopts the path without the original author's help and can roll back on its own. |
| Many teams with different risk levels | Self-service environments, approved integrations, policy checks, observable usage and a supported upgrade path | Service-specific release decisions, staffing and support | A representative migration includes a team staying on the old version, an urgent fix and an expired exception. |
| Existing enterprise platform | Integrate with identity, repository permissions, CI, artifact registry, change management and incident tooling | Named approver, service objectives and the business consequence of errors | Evidence survives a failure across systems. Teams can retrieve it without rebuilding a parallel process. |

A platform group can maintain one test runner while domain teams supply different refund rules. Share minimum safeguards centrally and let each team own its examples, training and release decisions within those limits.

Watch an engineer new to the service find the task template, revise a fixture, interpret a failure and restore the previous version. Can the lead trace an exception to its owner and expiry? Fix the points where either person needed help before investing in a portal.

## Decide whether to expand

A department wants to add a second team after an assistant halves coding time. Both groups completed 20 matched changes with equal follow-up.

| Hours for 20 accepted changes | Coding | Review | Corrections |
|---|---:|---:|---:|
| Current process | 10 | 4 | 2 |
| With the assistant | 5 | 8 | 3 |

Would you expand? What if review takes five hours instead of eight?

<details>
<summary>Check the whole process</summary>

Both paths take 16 labor-hours, or 48 minutes per acceptance. Review time doubles. Check [who can take that work](adoption.md#can-the-reviewer-finish) and include tool costs before deciding. Labor hours alone cannot tell you how long the customer waited.

At five hours of review, the assisted path takes 13 hours, or 39 minutes per acceptance. That saves nine minutes per job. Price the time by role and check for regressions before trying it on the next team. If corrections went unrecorded, wait for the missing evidence. Entering zero would invent a saving.

</details>

Agree on eligible work, exclusions, who accepts it, follow-up time and stop conditions before a trial. Keep waiting time, quality, cost and customer impact separate. Stop expansion on an unresolved critical failure. If gains occur on one type of task, limit the rollout to that work.

These figures illustrate a design choice. They cannot establish productivity gains or enterprise adoption.

[Make the rollout decision](../FIELD_GUIDE.md) · [Check a third team](adoption.md#check-a-third-team) · [Return to the engineering map](map.md)
