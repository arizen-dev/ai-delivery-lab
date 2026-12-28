# AI Delivery Lab

Two teams install the same review instructions. One gets more changes accepted at lower cost. The other gets fewer accepted. **Should both teams keep the update?**

**Review the evidence** · [Check the current approval and scan for the same build](FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now), then [compare costs and accepted changes by team](FIELD_GUIDE.md#3-the-director-checks-what-earned-another-trial). The records are fictional.

**Try it yourself** · Skip those tables and start with the cases below.

## Run a two-team rollout

Before running either command, read [cases 2 and 3](FIELD_GUIDE.md#make-the-calls). Skip the importer for now. Can Blue and Coral install version 2 (v2)? Should they keep it? If Coral’s review bill goes missing, what stays installed and who can unblock the next trial?

Use CPython 3.12 from the source root. No installation, model, credentials or network needed.

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
```

<details>
<summary>Check both rollout decisions</summary>

Look for `frozen ALLOW | current HOLD | renewed with scan ALLOW`. Each team needs a fresh approval and a security scan. Compared with 90 accepted changes out of 100, Blue drops to 88 and rolls back. Coral reaches 92 at lower cost per acceptance. Its director can authorize another limited trial.

The second run removes Coral’s review bill. Coral stays on v2, but expansion waits for Finance (`REVIEW`). [Try a bill of $272, then $272.01](FIELD_GUIDE.md#try-a-changed-condition). With 92 acceptances both times, can one cent reverse the decision?

</details>

[Trace approval, rollout and recovery](FIELD_GUIDE.md#from-approval-to-recovery) · [Reconcile a lost reply](FIELD_GUIDE.md#what-if-a-release-reply-is-lost)

## Choose an exercise

**Build with AI.** An assistant suggests a code change. [Check which patch accepts a file with 100 rows](FIELD_GUIDE.md#1-the-reviewer-checks-the-rule). The two-team rollout above concerns a separate set of review instructions. Approval belongs to the exact change the reviewer saw.

**Operate an AI feature.** A model routes customer requests every night. Switching off a developer’s assistant leaves that job running. [Compare saved actions](docs/runtime.md#run-a-paired-decision) to see how a new version can get the same score while answering a refund request that staff should handle.

<img src="docs/figures/overview.png" width="386" alt="Three separate simulations test the import limit, current release permission and the required refund referral. People decide whether to merge, release or expand.">

[Figure source (D2)](docs/figures/overview.d2) · [Open full size](docs/figures/overview.png) · [Engineering map](docs/map.md) · [Field guide](FIELD_GUIDE.md) · [Team decision record](FIELD_GUIDE.md#team-decision-record)

## Topic index

| Follow a change | Practice and design |
| --- | --- |
| [Discovery, models and coding agents](docs/development.md) | [Count data rows through a release](docs/imports.md) · [Refactor a compatibility wrapper](docs/maintenance.md) |
| [Build provenance, CI/CD and recovery](docs/release.md) | [Check a queued approval](FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now) · [Recover after a lost reply](FIELD_GUIDE.md#what-if-a-release-reply-is-lost) |
| [Operate a runtime AI feature](docs/runtime.md) | [Compare recorded actions](docs/runtime.md#run-a-paired-decision) · [Diagnose a live regression](docs/runtime.md#contain-a-runtime-failure) |
| [Adoption, governance and economics](docs/adoption.md) | [Check qualified capacity](docs/adoption.md#can-the-reviewer-finish) · [Compare teams](FIELD_GUIDE.md#which-teams-can-expand) |

## Find your decision

| Stage | Build with AI | Ship an AI feature |
| --- | --- | --- |
| Discover and specify | [Choose a task and an independent acceptance rule](docs/map.md#start-with-the-problem) | [Compare the current service with a simpler alternative](docs/map.md#choose-an-architecture) |
| Design and implement | [Select tools, context and agent permissions](docs/map.md#bound-the-work) | [Choose where human review belongs](docs/map.md#choose-an-architecture) |
| Test and review | [Distinguish two green patches](FIELD_GUIDE.md#1-the-reviewer-checks-the-rule) | [Evaluate quality, refusals, latency and cost](docs/map.md#evaluate-the-feature) |
| Build and release | [Check dependencies, CI and queued approvals](docs/map.md#verify-the-build) | [Limit exposure and compare live outcomes](docs/map.md#release-in-stages) |
| Operate and recover | [Reconcile a lost reply before retrying](FIELD_GUIDE.md#what-if-a-release-reply-is-lost) | [Contain a bad response and restore a safe path](docs/map.md#respond-to-a-failure) |
| Adopt and govern | [Check which teams benefited](FIELD_GUIDE.md#which-teams-can-expand) | [Divide team and enterprise responsibilities](docs/map.md#assign-ownership) |

**What runs here.** Release records live in memory. Compare saved routing actions with `python3 -ESB feature.py`. The importer explanation case is a [paper exercise](FIELD_GUIDE.md#try-a-runtime-decision). The lab performs no deployment and measures no assistant’s productivity. The [patch tests](test_decisions.py) run trusted snippets in local subprocesses. Keep untrusted code and private inputs out.

```sh
python3 -ESB -m unittest -v
```

[Review checklist](checklist.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
