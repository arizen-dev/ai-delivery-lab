# AI Delivery Lab

A practical guide to building a team delivery process and reviewing AI-assisted changes.

Test a patch against the approved requirement. Then decide which teams can release it, how to recover from a failed rollout and whether to expand the pilot.

[Design an AI software factory](docs/factory.md) for a first team and plan wider adoption, or follow the [engineering map](docs/map.md) from development to operations. A service that calls a model also needs evidence of what happened to its users. The offline Python exercises use fictional records. They simulate releases and replay service actions without deploying software or measuring developer productivity.

To follow a release, [check the approval and scan for a build](FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now), then [compare costs and accepted changes by team](FIELD_GUIDE.md#3-the-director-checks-what-earned-another-trial). If you prefer to make the decisions yourself, begin with the [two-team rollout](#run-a-two-team-rollout) before opening those tables.

Have a pilot of your own? [Adapt the third-team example](docs/adoption.md#check-a-third-team) to check costs and a required staff handoff separately.

## Run a two-team rollout

Blue and Coral are considering the same update to their code review instructions. A release owner decides whether each team can install version 2 (v2). A director then decides whether to continue the trial.

Read [cases 2 and 3](FIELD_GUIDE.md#make-the-calls) before running the commands. Which teams can install v2, and which should keep it? If Coral’s review bill goes missing, what stays installed and who can unblock the next trial?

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

Each run starts with a fresh history in memory. When you [trace approval, rollout and recovery](FIELD_GUIDE.md#from-approval-to-recovery), keep the receipts from each run together.

## Choose an exercise

In the [code review exercise](FIELD_GUIDE.md#1-the-reviewer-checks-the-rule), two patches pass their tests. Only one accepts a file with exactly 100 data rows as required. The importer is separate from the review instructions in the rollout above.

In the [service exercise](docs/runtime.md#run-a-paired-decision), a model routes customer requests every night. A new version gets the same score but answers a refund request that staff should handle. Turning off the developer’s assistant would leave the nightly job running. Compare the saved actions with `python3 -ESB feature.py`. Designing an explanation for a rejected import is a separate [paper exercise](FIELD_GUIDE.md#try-a-runtime-decision).

<img src="docs/figures/overview.png" width="386" alt="Three separate simulations test the import limit, current release permission and the required refund referral. People decide whether to merge, release or expand.">

[Figure source (D2)](docs/figures/overview.d2) · [Open full size](docs/figures/overview.png) · [Field guide](FIELD_GUIDE.md) · [Team decision record](FIELD_GUIDE.md#team-decision-record)

## Topic index

For work on the codebase, start with [requirements and coding assistants](docs/development.md), then try [the importer](docs/imports.md) or [a maintenance change](docs/maintenance.md). The [release guide](docs/release.md) follows the build through deployment and recovery.

For a feature that calls a model, start with [runtime evaluation and incident response](docs/runtime.md). Before expanding a pilot, check [review capacity](docs/adoption.md#can-the-reviewer-finish) and [costs by team](docs/adoption.md).

## Find your decision

- **Before a merge**, [define the acceptance rule](docs/map.md#start-with-the-problem) and [limit what the assistant can do](docs/map.md#bound-the-work).
- **Before a rollout**, [verify the build](docs/map.md#verify-the-build), [evaluate the feature](docs/map.md#evaluate-the-feature) and [choose the first group of users](docs/map.md#release-in-stages).
- **After an incident**, [contain a bad response](docs/runtime.md#contain-a-runtime-failure) or [check whether a release took effect before retrying](FIELD_GUIDE.md#what-if-a-release-reply-is-lost).
- **Before expanding**, [compare the teams](FIELD_GUIDE.md#which-teams-can-expand) and [assign responsibility for the decision](docs/map.md#assign-ownership).

The [patch tests](test_decisions.py) run trusted snippets in local subprocesses. Keep untrusted code and private inputs out.

```sh
python3 -ESB -m unittest -v
```

[Review checklist](checklist.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
