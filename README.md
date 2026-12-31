Three guides · **[AI SDLC & Org](https://github.com/arizen-dev/ai-delivery-lab)** ↔ [RAG & Evidence](https://github.com/arizen-dev/retrieval-replay) ↔ [Agent Runtime](https://github.com/arizen-dev/agent-engineering-lab)

<a id="ai-delivery-lab"></a>

# AI-Assisted Software Delivery

**A pull request goes green on retry. Did the change fix the problem, or did fewer tests run?**

AI Delivery Lab helps you compare a patch with the tests that actually ran. You can also check whether each team can ship the build and whether reviewers can keep up as more people use coding assistants.

To [investigate the green retry in five minutes](LEARN.md), compare the tests that ran with the ones the team required. Even if they all pass, can both teams ship the build? [Try it in 60 seconds](#try-it-in-60-seconds) with two fictional teams.

**Leads** [Decide whether to expand](docs/adoption.md) · **Builders** [Inspect a real test failure](TRACE.md#review-a-real-test-only-fix) · **Operators** [Recover after a timeout](docs/release.md#recover-after-a-timeout)

[Where does AI make sense in software delivery?](docs/where-ai-helps.md) · [Ten decisions](#ten-decisions) · [Offline guide](docs/atlas.html) · All Python checks run locally.

<a id="quickstart"></a>

## Try it in 60 seconds

Two teams have a fresh approval and a passing scan for the same build. Can both ship it?

From the project root on Linux with Python 3.12, run this without installing anything.

```sh
PYTHONPATH=src python3 -B -m ai_delivery.cli check-release \
  examples/policy.json examples/receipts.json --at 2026-03-10T10:00:00Z
```

<details>
<summary>Why the two teams get different results</summary>

```text
returns | PASS | pins, approval and scan match
orders | HOLD | skills mismatch
Release | HOLD
```

Exit 1 is expected. Both records list review instructions at `v4`. Returns requires `v4`. Orders still requires `v3`. Rebuild the Orders bundle with its required version, then get a fresh scan and approval.

Compare the [team rules](examples/policy.json) with the [release records](examples/receipts.json). Changing the receipt alone would leave the wrong instructions in the build.

</details>

### Follow a pull request

[Eight checks passed. Would you merge?](LEARN.md#level-1-basic) Inspect a protected timestamp edit, find the eight missing test results and see what the full run catches. [Compare the first failure with the green retry](TRACE.md#compare-the-records) in an offline report.

To review your own records, install the CLI in a Python 3.12 virtual environment. This example counts how many pull requests each reviewer handled.

```sh
pip install -e .
ai-delivery audit-prs examples/prs.json --reviewer-ceiling 2
```

One reviewer handled two distinct pull requests, exactly at the limit. Asking for changes and later approving the same pull request counts once. The assisted change took two hours and required rework. The other took four hours. One example per group tells you too little to estimate time saved.

## Ten decisions

For a review, start at [D05](docs/map.md#d05). For a rollout, go to [D08](docs/map.md#d08). For a decision about funding the next pilot, see [D10](docs/map.md#d10).

The [offline guide](docs/atlas.html) lets you filter by role, test or symptom. On GitHub, choose **Download raw file** and open the saved HTML in a browser.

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

**Runnable in lab** links to tests you can run locally. **Decision guide** links to the choice your team needs to make and the evidence to check.

| Decision | Runnable in lab | Decision guide |
|---|---|---|
| [D01 Is AI worth using?](docs/map.md#d01) | Blue used the assistant on 96 of 100 changes. Reviewers accepted 88 instead of 90 at the same cost per acceptance. [test_pilot.py](test_pilot.py) | Compare the assistant with a simple rule before expanding. [Open D01](docs/map.md#d01) |
| [D02 What counts as a record?](docs/map.md#d02) | A file with one header and 100 records passes. A file with 101 data records fails. [test_intake.py](test_intake.py) | Agree on the header rule before counting records. [Open D02](docs/map.md#d02) |
| [D03 What can a model decide?](docs/map.md#d03) | With no record of how support handled a refund, the checker leaves the case unscored. [test_feature.py](test_feature.py) | Let the parser count records. Try the model on explanations. [Open D03](docs/map.md#d03) |
| [D04 Which files can the assistant edit?](docs/map.md#d04) | Stripping the first directory from a patch can hide a protected file. The checker stops if the path is ambiguous. [test_change.py](test_change.py) | Keep control of protected files outside the proposed change. [Open D04](docs/map.md#d04) |
| [D05 Did the retry cover the change?](docs/map.md#d05) | Eight selected tests pass. The full run catches a time zone error. [test_change.py](test_change.py) · [test_review_pr.py](test_review_pr.py) | Compare the names of the tests that ran with the required suite. [Open D05](docs/map.md#d05) |
| [D06 Does the bill match this build?](docs/map.md#d06) | Both attempts pass their tests. One cent over budget still blocks the run. [test_review_pr.py](test_review_pr.py) | Match each report to the build and count the cost of every attempt. [Open D06](docs/map.md#d06) |
| [D07 What did the average hide?](docs/map.md#d07) | The score stays at two out of three even after a refund request stops reaching a person. [test_feature.py](test_feature.py) | Check every mandatory handoff before comparing totals. [Open D07](docs/map.md#d07) |
| [D08 Can one team roll back?](docs/map.md#d08) | Blue returns to v1 while Coral keeps v2. A separate check catches a rule the earlier procedure cannot read. [test_journey.py](test_journey.py) · [test_skills.py](test_skills.py) | Check that the old procedure and rule work together and can handle queued jobs. [Open D08](docs/map.md#d08) |
| [D09 Did deployment finish?](docs/map.md#d09) | The receiver’s records show that Blue installed v2 and rolled back. Retrying would charge Blue twice. [test_recovery.py](test_recovery.py) | Check the original receipt before retrying. Pause writes if the records disagree. [Open D09](docs/map.md#d09) |
| [D10 Which team should expand?](docs/map.md#d10) | Both trials cost $828 for 92 accepted jobs. Priority needs 48 accepted jobs. It falls short with 46 in the first trial and meets the minimum in the second. [test_dispatch.py](test_dispatch.py) | Check each team’s minimum before pooling results. [Open D10](docs/map.md#d10) |

**When a policy exception goes missing**, [Retrieval Replay](https://github.com/arizen-dev/retrieval-replay#r10) helps locate the loss. [Agent Runtime](https://github.com/arizen-dev/agent-engineering-lab/blob/main/map.md#a07) checks whether an action already took effect. Hold the affected action while the [release owner](docs/map.md#d08) decides whether to roll back. Each lab uses its own records.

## Use your own records

- **Review a patch.** [Match the diff, test report and exact build](ARCHITECTURE.md#check-the-exact-build). A passing suite on a different package leaves your release untested.
- **Check capacity or release policy.** [Supply a PR export or Git metadata](docs/inputs.md#review-load), or [compare team policies with receipts](docs/inputs.md#release-evidence). Omit `--at` to use the current UTC time. Use aliases and keep your files outside the repository.
- **Connect CI.** [Keep earlier attempts in a job summary](LEARN.md#summarize-the-attempts-in-github-actions), [save a PR comment or SARIF file](TRACE.md#save-a-ci-decision) or [try the Actions templates offline](examples/workflows/README.md).

The command exits `0` when the supplied checks pass, `1` on a known violation and `2` for incomplete or invalid evidence. In valid input, a known violation still blocks the change when a different observation is missing.

## Five-minute architecture review

Suppose 50 developers share ten AI skills. A faulty update reaches one team. Can you restore its previous version without moving the others? The [five-team example](skills.py) gives each team its own version selection. The [release guide](docs/release.md) shows where to recheck permission, and [the recovery example](FIELD_GUIDE.md#what-if-a-release-reply-is-lost) shows which receipt makes a retry unnecessary.

## Run a two-team rollout

[Compare the teams](examples/simulations/README.md) with one review bill missing. Then [change a handoff deadline](docs/adoption.md#check-a-third-team). The cheapest option may leave a customer waiting. Before expanding, compare accepted work over equal periods, include review and rework costs and check that qualified staff can cover the next shift.

## Choose an exercise

- **Review AI-assisted code.** [Two patches pass their own tests](FIELD_GUIDE.md#1-the-reviewer-checks-the-rule). Only one accepts exactly 100 data rows under the approved rule.
- **Operate an AI feature.** [A model keeps the same score](docs/runtime.md#run-a-paired-decision) while answering a refund request that staff should handle. Turning off the coding assistant leaves that service running. Compare its saved actions with `python3 -ESB feature.py`.
- **Design a service.** [Work through an explanation for a rejected import](FIELD_GUIDE.md#try-a-runtime-decision) before deciding whether the product needs a model.

<img src="docs/figures/overview.png" width="386" alt="Three separate simulations test the import limit, current release permission and the required refund referral. People decide whether to merge, release or expand.">

[Figure source (D2)](docs/figures/overview.d2) · [Open full size](docs/figures/overview.png) · [Field guide](FIELD_GUIDE.md) · [Team decision record](FIELD_GUIDE.md#team-decision-record)

## Topic index

[Requirements and coding assistants](docs/development.md) · [Importer](docs/imports.md) · [Maintenance](docs/maintenance.md) · [Runtime evaluation](docs/runtime.md) · [Review capacity](docs/adoption.md#can-the-reviewer-finish) · [Costs by team](docs/adoption.md)

## Find your decision

- **Merge** · [Define the rule](docs/map.md#start-with-the-problem) and [limit what the assistant can do](docs/map.md#bound-the-work).
- **Release** · [Verify the build](docs/map.md#verify-the-build), [evaluate the feature](docs/map.md#evaluate-the-feature) and [choose the first users](docs/map.md#release-in-stages).
- **Recover** · [Contain a bad response](docs/runtime.md#contain-a-runtime-failure) or [check the deployment before retrying](FIELD_GUIDE.md#what-if-a-release-reply-is-lost).
- **Expand** · [Compare teams](FIELD_GUIDE.md#which-teams-can-expand) and [identify who decides](docs/map.md#assign-ownership).

## What this doesn't do

The CLI reads local evidence. It cannot authenticate the exporter, approve a merge or deploy a build. A release service still has to check current permission. If your [existing CI checks](TRADEOFFS.md) already answer the question, keep them. The [batch benchmark](TRADEOFFS.md#measure-one-review-at-a-time) measures local processing cost. It can’t establish a productivity gain.

The [patch tests](test_decisions.py) run trusted snippets in subprocesses. Run the suite only on a trusted checkout. Keep third-party code and private inputs out.

```sh
python3 -ESB -m unittest -v
```

[Review checklist](checklist.md) · [Engineering map](docs/map.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
