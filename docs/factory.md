# Build an AI software delivery capability

An AI software factory is the set of people, tools and controls that takes an idea through development, review, deployment and support. Its practical test is whether another team can use the same path to deliver a change, explain what happened and recover when necessary.

A coding assistant changes how software is made. A feature that calls a model changes how the software behaves for users. An organization can adopt either independently. A team shipping both needs two kinds of evidence. A well-tested patch can still call a model that mishandles a customer request.

[Engineering map](map.md) · [Develop with an assistant](development.md) · [Operate a model-backed feature](runtime.md) · [Plan adoption](adoption.md)

## Begin with one value stream

Choose a recurring job with an owner and a visible finish. For example, a logistics team changes a validator whenever a carrier revises its import specification. Observe a routine change, a rejected change and a correction after release. Record time spent waiting for clarification, writing code, reviewing, testing and correcting the result. If most delays come from an ambiguous specification, settle the rule first.

Pick one improvement. An assistant might draft boundary tests from an approved rule, propose a patch in an isolated branch or help a reviewer locate affected callers. Start where the output can be checked independently and where a miss is recoverable. Retain the current manual route for comparison and fallback.

## What the factory needs

Use this as a design checklist. A small team may already have most of the components in its issue tracker, repository and delivery pipeline.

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

The most important interfaces are ordinary records. Carry the rule revision into review, the reviewed build into the release, and the release identifier into support. A model version alone cannot identify the tested system.

## Connect the pieces on one change

A carrier adds a header row. The business rule still allows 100 data records. A file with 101 lines might now be acceptable. Work through the change before choosing a platform.

1. **Agree on the invariant.** A header plus 100 records passes. Without a header, 101 records fail. Agree on the permitted file dialect and how to identify a header. Test [the importer](imports.md) with both cases.
2. **Prepare the workspace.** Pin the parser, its callers and the current rule. Give the assistant the smallest relevant working set. Ask for a proposed change and evidence. Keep protected tests and deployment rights outside its write scope.
3. **Challenge the patch.** Check the raw input, parser output and validator independently. A patch subtracting one from every file would admit an oversized headerless import. [Check whether a second validator would repeat the mistake](development.md#when-is-a-validator-worth-keeping). Compare a [direct fix and a coding agent](development.md#compare-a-coding-agent-with-the-direct-fix).
4. **Integrate and release.** Review the actual diff, build once and verify the same artifact in a limited rollout. If the new parser writes a different queue format, [test the old reader](release.md#can-the-old-build-read-the-queue) before relying on a feature flag.
5. **Observe the user outcome.** Confirm the intended records arrived once at the destination. Match rejections to the rule and delayed corrections to the original jobs. If the assistant also explains errors to customers, test that service [on its own cases](runtime.md#run-a-paired-decision).
6. **Feed the result back.** Add a newly discovered dialect to the independent test set with its expected result. Change the task instructions if they omitted a premise. If the manual fix is as reliable and takes less total work, keep it.

## Introduce it into an organization

Start with the organization's actual decision rights. The team that owns the service remains accountable for its behavior. Shared services should remove repeated work while leaving each team able to stop a rollout.

| Situation | What to share | What stays local | Evidence to advance |
|---|---|---|---|
| One team learning | A sample task, approved data boundary, review checklist and fallback | Rule, implementation, acceptance and incident ownership | A second engineer reproduces one change and rejects a plausible bad one. |
| Several teams repeating work | Versioned templates, test runners, a model access policy and cost labels | Domain examples, rollout windows and exceptions | Another team adopts the path without the original author's help and can roll back on its own. |
| Many teams with different risk levels | Self-service environments, approved integrations, policy checks, observable usage and a supported upgrade path | Service-specific release decisions, staffing and support | A representative migration includes a team staying on the old version, an urgent fix and an expired exception. |
| Existing enterprise platform | Integrate with identity, repository permissions, CI, artifact registry, change management and incident tooling | Named approver, service objectives and the business consequence of errors | Evidence survives a failure across systems. Teams can retrieve it without rebuilding a parallel process. |

A **central team** can own common infrastructure and minimum safeguards. A **federated model** lets domain teams maintain their own examples, teaching and release policies within those limits. Choose ownership component by component. If two teams disagree on what counts as an acceptable refund, they may need different evaluations while sharing the same runner.

Run a short onboarding exercise. Have an engineer new to the service find the current task template, revise a fixture, interpret a failed check and recover the previous version. Have a team lead trace an exception to its owner and expiry. Record where they needed help. Fix those points before investing in a larger portal.

## Decide whether to expand

A department proposes adding a second team after an assistant halves patch writing time. On 20 matched changes, the current process uses 10 hours to write code, 4 to review it and 2 for corrections. With the assistant, writing takes 5 hours, review takes 8 and corrections take 3. All 20 are eventually accepted in each run. Both groups have had the same follow-up period.

What improved? Would you add the team? What changes if review falls to 5 hours, or if correction records are missing?

<details>
<summary>Check the whole process</summary>

Both paths take 16 labor-hours, or 48 minutes per acceptance. The assistant moved work to reviewers and introduced a possible queue. Labor time cannot establish elapsed delivery time. Check [reviewer availability](adoption.md#can-the-reviewer-finish) and include tool costs before deciding.

With five hours of review the assisted path takes 13 hours, or 39 minutes per acceptance. That saves nine minutes per job. Price the time by role, include operating costs and check for regressions before a limited trial. If correction records are missing, postpone the comparison. A zero entered for missing work creates a fictional saving.

</details>

For the next decision, keep quality, waiting time, user impact and cost visible separately. Record the eligible workload, excluded work, acceptance owner, observation window and stopping conditions. Stop expansion on an unresolved critical failure. If gains occur in just one kind of task, offer the capability there and keep the simpler path elsewhere.

This chapter describes an organizational design. The local exercises simulate selected decisions. They cannot establish productivity gains, enterprise adoption or the performance of any provider.

[Make the rollout decision](../FIELD_GUIDE.md) · [Check a third team](adoption.md#check-a-third-team) · [Return to the engineering map](map.md)
