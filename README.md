Three guides · **[AI SDLC & Org](https://github.com/arizen-dev/ai-delivery-lab)** ↔ [RAG & Evidence](https://github.com/arizen-dev/retrieval-replay) ↔ [Agent Runtime](https://github.com/arizen-dev/agent-engineering-lab)

<a id="ai-delivery-lab"></a>

# AI-Assisted Software Delivery

**A pull request goes green on retry. Did the change fix the problem, or did fewer tests run?**

AI Delivery Lab helps you compare a patch with the tests that actually ran. You can also check whether each team can ship the build and whether reviewers can keep up as more people use coding assistants.

Check a release for two fictional teams. [Try it in 60 seconds](#try-it-in-60-seconds)

[Inspect a real test failure](TRACE.md#review-a-real-test-only-fix) · [Ten decisions](#ten-decisions) · [Offline guide](docs/atlas.html)

The Python checks run locally. To use the offline guide, download `docs/atlas.html` and open it in your browser.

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
