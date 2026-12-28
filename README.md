# AI Delivery Lab

**Should a team expand its AI coding pilot?** Engineering leads, reviewers and platform owners can rehearse three decisions here. Which patch preserves the requirement? Does a queued build still have permission to ship? Which teams have earned another trial?

Bring Python 3.12 and a source copy. The lab supplies fictional requirements, review instructions, approvals and costs. It returns decisions, reasons and local records of which versions each team applied. No assistant, service or deployment is required.

## Choose a starting point

| Your decision | Start here | Defer until you have evidence |
| --- | --- | --- |
| Select a first pilot | [Choose a reversible task and name the reviewer](FIELD_GUIDE.md#choose-controls-for-the-risk) | Broad adoption when you lack a baseline, fallback or owner. |
| Give an assistant more autonomy | [Check a proposed patch](#1-both-patches-pass) and [recheck current authority](FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now) | Write access until independent tests and recovery work. |
| Expand across teams | [Compare five teams](#3-five-teams-one-rollout-decision) and [check what pooled gains hide](FIELD_GUIDE.md#which-teams-can-expand) | A shared default when teams need independent recovery. |
| Contain a failure | [Trace the applied version and undo one rollout](FIELD_GUIDE.md#stop-recover-and-reassess) | Restarting work until the incident owner clears it. |

## Run a two-team rollout

From the repository root, try the [connected exercise](journey.py). For a workshop, [record your predictions first](FIELD_GUIDE.md#make-the-calls).

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
python3 -ESB journey.py
```

Both queued changes originally qualified. A new rule requires a security scan and current approval. After both checks pass, Blue and Coral each apply version 2 of the review instructions. Blue accepts two fewer changes, so it returns to version 1. Coral can continue a limited trial. Remove Coral’s review cost and expansion waits for Finance, even though its installed version stays the same.

The third command prints the JSON evidence. Compare `applied_pins` with `final_pins` and follow each rollback to its original receipt. These are in-memory changes. The pilot outcomes are supplied figures, so the exercise cannot measure a coding assistant’s impact.

[AI-assisted delivery field guide](FIELD_GUIDE.md) · [Team decision record](FIELD_GUIDE.md#team-decision-record) · [Review checklist](checklist.md) · [Contribute a case](CONTRIBUTING.md)

## Three independent exercises

The importer and five-team pilot below let you examine one decision at a time. The importer is separate from the review instructions used in the two-team rollout.

## 1. Both patches pass

A shop accepts files with **up to 100 rows**. The importer currently uses `rows < 100`. A test expecting 100 rows to be accepted fails.

| Proposed patch | Code | Test at 100 |
| --- | --- | --- |
| A | Change the comparison to `rows <= 100` | Keep accepting 100 |
| B | Keep `rows < 100` | Change the test to reject 100 |

Predict the result at 99, 100 and 101. Which patch would you approve? What changes if the approved limit says **under 100**? What if you cannot find the approved rule?

## 2. A release waits

A reviewer approves a specific build until tick 5. The team has permission to skip a smoke test until tick 3. Expiry is exclusive. The queue receives the job at tick 1. All other checks pass.

Can it ship at tick 2? At tick 3? What if the team runs the smoke test before tick 3 and the build is unchanged? Try a different build under the original approval.

## 3. Five teams, one rollout decision

Amber stays on version 1. Four other teams try version 2 of the review instructions. All four pilots have current approval. For each pilot, compare 100 matched changes under two processes. The original process accepted 90 at a total cost of $900. A change counts once after review. The assisted process includes manual fallback. Costs cover all direct work, review and rework. Setup is excluded. These figures are fictional inputs.

| Team | Used assistant | Accepted | Total cost | Safety incidents |
| --- | ---: | ---: | ---: | ---: |
| Blue | 96 | 88 | $880 | 0 |
| Coral | 65 | 92 | $828 | 0 |
| Jade | 79 | 93 | Rework unknown | 0 |
| Violet | 82 | 94 | $820 | 1 |

A manager wants to expand the team with highest usage. Compare cost per accepted change, lost outcomes, incidents and missing data first. Require approval and no incident. Stop for fewer acceptances or higher unit cost. Review missing inputs. Otherwise continue the pilot when either measure improves. Which team earns another trial? If Blue alone rolls back, which other teams change under a shared default? Who acts on the incident before work resumes?

## Run locally

From the extracted folder, use CPython 3.12. The examples use the standard library, local subprocesses and temporary files. No credentials, account, model or external service is needed. The review executes only the included, trusted snippets. Never substitute untrusted patches.

```sh
python3 -ESB replay.py
python3 -ESB pilot.py
python3 -ESB -m unittest -v
```

[Check the decisions](answers.md) after recording yours. [Use the review checklist](checklist.md) on another fictional change. These controls trust the supplied policy, clock, test results and identity records. They perform no deployment.


## Explore the code

| Decision | Implementation | What to change |
| --- | --- | --- |
| Merge | [Two repairs](replay.py) and [independent checks](test_decisions.py) | Predict the boundary under a different approved rule. |
| Release | [Policy check](release_policy.py) | Run `python3 -ESB release_policy.py` to compare the original decision with a fresh check for each of 37 cases. |
| Rollout | [Matched pilot](pilot.py), [decision rule](rollout.py) and [team versions](skills.py) | Try 91 accepted changes for Blue and reassess the cost. |

The pilot figures and code changes are invented. The modules illustrate separate decisions. They do not execute a connected deployment or measure a coding assistant. Keep real code and records out of this lab.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)

## Adapt the lab

Start with the [worksheet](FIELD_GUIDE.md#team-decision-record) and one new fictional change. Keep the approved requirement outside the patch. Compare a manual review with the executable checks using the same evidence. If the checklist supports the same decision at lower effort, keep it.

**Beyond the lab.** An organization building an AI delivery platform would need authenticated identities, trustworthy CI evidence, durable receipts, monitoring and incident ownership. Start with one team’s reversible workflow. Add shared policy enforcement when separate implementations make inconsistent decisions. Keep team overrides bounded and test revocation before adding autonomy. This repository provides exercises and review tools. It has no production control plane.
