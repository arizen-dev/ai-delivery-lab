**[AI SDLC & Org](https://github.com/arizen-dev/ai-delivery-lab)** ↔ [RAG & Evidence](https://github.com/arizen-dev/retrieval-replay) ↔ [Agent Runtime](https://github.com/arizen-dev/agent-engineering-lab)

<a id="ai-delivery-lab"></a>

# AI-Assisted Software Delivery

**Decide what a team can ship and when to expand.**

**Eight checks passed. Would you merge?**

A contributor changed the protected timestamp parser.<br>
The previous build passed 16 required tests.

[Inspect the patch and reports](LEARN.md#level-1-basic) · [Decide who can release](docs/map.md#d05) · [Price the pilot](docs/map.md#d10)

<details>
<summary>Reveal the evidence and next step</summary>

Hold the change. Eight required results are unaccounted for. The full run fails one of 16 tests. The parser reports five hours for a four-hour interval, so an on-time review could look late. Ask the code owner for an independent review. Restore the build and run the suite again. A fresh 16/16 clears this check alone.

Who can vouch for the required tests if the same runner supplied the patch and its baseline? Ask the independent test owner for the approved list and the release owner for authorization. Matching files alone cannot establish either.

</details>

[Quickstart](#quickstart) · [Ten decisions](#ten-decisions) · [Download the offline atlas](docs/atlas.html) · [Design a delivery process](docs/factory.md)

On GitHub, choose **Download raw file** and open the saved HTML locally. The examples use synthetic data. The team owns its policy versions, pilot outcomes and rollback.

**Local reproduction → supervised pilot → wider rollout.** First reproduce the failure and repair. A pilot needs an accountable reviewer and a tested way back. Expand only with matched cohorts, stable acceptance and enough qualified reviewers. Compare total cents, including review and rework, per accepted outcome at equal follow-up. Leave missing costs and zero denominators unscored.

A coding assistant can help change an importer (D02–D06). A product can call a model to explain a rejected import (D07–D09). A team can do either or both.

## Quickstart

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

## Ten decisions

Choose a route or start at the decision you own. Each link opens a prediction, a local test and the change that would reverse the result.

- **Leader** · [D01 Choose a baseline](docs/map.md#d01) → [D05 Verify independently](docs/map.md#d05) → [D10 Price the pilot](docs/map.md#d10)
- **Builder** · [D02 Define a record](docs/map.md#d02) → [D04 Bound the edit](docs/map.md#d04) → [D06 Bind the release](docs/map.md#d06)
- **Operator** · [D07 Evaluate a feature](docs/map.md#d07) → [D08 Roll back one team](docs/map.md#d08) → [D09 Resolve a timeout](docs/map.md#d09)

```mermaid
mindmap
  root((May this team ship))
    Frame
      D01 Strategy and triage
      D02 Requirements and context
      D03 Architecture and selection
    Change
      D04 Assisted development
      D05 Independent verification
      D06 Build and release gates
    Operate
      D07 Feature evaluation
      D08 Skills and progressive rollout
      D09 Incident recovery
    Expand
      D10 Economics governance and enablement
```

- **Frame** · [D01 Choose a baseline](docs/map.md#d01) → [D02 Define a record](docs/map.md#d02) → [D03 Choose the component](docs/map.md#d03)
- **Change** · [D04 Bound the edit](docs/map.md#d04) → [D05 Verify independently](docs/map.md#d05) → [D06 Bind the release](docs/map.md#d06)
- **Operate** · [D07 Evaluate a feature](docs/map.md#d07) → [D08 Roll back one team](docs/map.md#d08) → [D09 Resolve a timeout](docs/map.md#d09)
- **Expand** · [D10 Price the pilot](docs/map.md#d10)

| Stage and decision | Local evidence | Organizational decision and risk |
|---|---|---|
| [D01 Is AI warranted?](docs/map.md#d01) | D01-1 [Runnable in lab] Blue uses the assistant most and still stops. [test_pilot.py](test_pilot.py) | D01-2 [Decision guide / Blueprint] Compare a rule with the current process. Usage alone cannot justify expansion. [Open D01](docs/map.md#d01) |
| [D02 What counts as a record?](docs/map.md#d02) | D02-1 [Runnable in lab] A header plus 100 records and 101 data rows give opposite decisions. [test_intake.py](test_intake.py) | D02-2 [Decision guide / Blueprint] Pin schema and header policy. A line count can reject valid data. [Open D02](docs/map.md#d02) |
| [D03 Which component may vary?](docs/map.md#d03) | D03-1 [Runnable in lab] A fixed rule evaluates recorded actions and defers on missing evidence. [test_feature.py](test_feature.py) | D03-2 [Decision guide / Blueprint] Keep counting deterministic. Compare explainers before granting tools. [Open D03](docs/map.md#d03) |
| [D04 What can the assistant change?](docs/map.md#d04) | D04-1 [Runnable in lab] An ambiguous patch prefix cannot clear a protected path. [test_change.py](test_change.py) | D04-2 [Decision guide / Blueprint] Limit write access. Reject changes that approve their own tests. [Open D04](docs/map.md#d04) |
| [D05 Is the change covered?](docs/map.md#d05) | D05-1 [Runnable in lab] The selected suite is green. The full run fails one required test. [test_change.py](test_change.py) · [test_review_pr.py](test_review_pr.py) | D05-2 [Decision guide / Blueprint] Demand an independent baseline. A green retry cannot diagnose flakiness. [Open D05](docs/map.md#d05) |
| [D06 Which bytes earned a pass?](docs/map.md#d06) | D06-1 [Runnable in lab] Both attempts pass. One extra cent can still hold the run. [test_review_pr.py](test_review_pr.py) | D06-2 [Decision guide / Blueprint] Bind every attempt. A quiet SARIF view can omit a run-level veto. [Open D06](docs/map.md#d06) |
| [D07 What regressed at equal totals?](docs/map.md#d07) | D07-1 [Runnable in lab] Two correct answers out of three can hide a lost refund referral. [test_feature.py](test_feature.py) | D07-2 [Decision guide / Blueprint] Protect critical cases before averaging. A missing capture needs investigation. [Open D07](docs/map.md#d07) |
| [D08 Can one team roll back?](docs/map.md#d08) | D08-1 [Runnable in lab] Blue returns to v1 while Coral keeps v2. D08-3 checks the procedure and rule as a pair. [test_journey.py](test_journey.py) · [test_skills.py](test_skills.py) | D08-2 [Decision guide / Blueprint] Check the prior pair and saved queue. A flag can leave incompatible state. [Open D08](docs/map.md#d08) |
| [D09 Did deployment finish?](docs/map.md#d09) | D09-1 [Runnable in lab] A lost reply resolves without another deployment. [test_recovery.py](test_recovery.py) | D09-2 [Decision guide / Blueprint] Contain drift. A timeout alone cannot prove non-delivery. [Open D09](docs/map.md#d09) |
| [D10 Who earns the next pilot?](docs/map.md#d10) | D10-1 [Runnable in lab] Both trials accept 92 at 82,800 cents. Priority accepts 46 or 48. [test_dispatch.py](test_dispatch.py) | D10-2 [Decision guide / Blueprint] Check each team’s floor. Pooling can hide a protected loss. [Open D10](docs/map.md#d10) |

**One missing exception, three decisions.** [Retrieval Replay](https://github.com/arizen-dev/retrieval-replay#r10) locates the missing evidence. [Agent Runtime](https://github.com/arizen-dev/agent-engineering-lab/blob/main/map.md#a07) checks the receiver before another write. The operator withholds the affected action. [Delivery](docs/map.md#d08) decides whether to reverse the release. Each example uses separate evidence.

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
