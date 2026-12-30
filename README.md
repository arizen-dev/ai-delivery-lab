# AI Delivery Lab

A practical guide to building a team delivery process and reviewing AI-assisted changes.

[Try a five-minute pull request review](LEARN.md). Compare a retry with a full run, verify a rollback and [summarize the attempts for GitHub Actions](LEARN.md#summarize-the-attempts-in-github-actions).

[Inspect the first failure beside a green retry](TRACE.md#compare-the-records) in an offline report. Or [replay a real test-only fix](TRACE.md#review-a-real-test-only-fix) to see why four passing tests can still require a code owner.

[Save a PR comment or SARIF file](TRACE.md#save-a-ci-decision) and check what the whole run cost, including retries. The CLI writes to stdout and contacts no code host. [Try the Actions templates offline](examples/workflows/README.md) or [measure the cost of checking 5,000 records](TRADEOFFS.md#measure-one-review-at-a-time).

**Did CI test this build and keep the required tests?** [Check the patch, JUnit report and approved artifact together](ARCHITECTURE.md#check-the-exact-build). A rebuilt package can contain a different policy even when the source and green test count stay the same. [When a plain CI check suffices](TRADEOFFS.md).

**Can reviewers keep up? Can each team ship this build?** Audit a local pull request export and check release receipts against each team’s approved skill versions. Both commands run offline and leave your systems unchanged.

From the checkout in a Python 3.12 virtual environment, install the CLI. Keep your exports outside the repository. Use aliases for team and reviewer IDs.

```sh
pip install -e .
ai-delivery audit-prs examples/prs.json --reviewer-ceiling 2
ai-delivery check-release examples/policy.json examples/receipts.json --at 2026-03-10T10:00:00Z
```

**Make the call before reading the result.** A reviewer requests a change, approves the revision and reviews another PR. How many PRs did they handle? Two teams have the same build and a green scan. Can both deploy if one team has pinned an older review skill?

<details>
<summary>Check the review and release decisions</summary>

The reviewer handled two distinct PRs. That fits the ceiling exactly. The assisted PR took two hours and required rework. The baseline PR took four. One example per group cannot establish that the assistant saved time.

Returns can ship under the supplied rule. Orders requires review skill `v3` and its receipt shows `v4`. The combined check prints `HOLD` and exits 1. Change the build inputs for Orders and obtain fresh evidence for that exact bundle before trying again. A green check for Returns cannot clear Orders.

</details>

## Use your own records

Replace the example paths with your files. [Export Git metadata or supply PR JSON](docs/inputs.md#review-load). [Check team policies and receipts](docs/inputs.md#release-evidence). Omit `--at` for the current UTC time. Exit `0` means the supplied checks pass, `1` means a known violation, and `2` means incomplete or invalid evidence. A hold takes priority over an unrelated missing observation in a valid input.

## Five-minute architecture review

For 50 developers sharing ten AI skills, publish immutable versions centrally and let each team pin the set it has approved. In the [five-team exercise](skills.py), roll one team back while peers stay on their selected version. Name who approves the change, where the receiver checks permission and what receipt would justify resuming after a timeout. Then decide whether review load and rework support expanding the pilot.

[Design an AI software factory](docs/factory.md) for a first team, or follow the [engineering map](docs/map.md) from requirements to operations. A service that calls a model needs [runtime checks](docs/runtime.md) in addition to delivery controls.

## Run a two-team rollout

[Try the rollout and missing-bill simulations](examples/simulations/README.md) with no live systems. Then [change a mandatory takeover deadline](docs/adoption.md#check-a-third-team) and compare the operational decision with the cost result.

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
