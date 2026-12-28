# AI delivery lab

A software director is deciding whether to expand an AI coding pilot. Reviewers must choose a patch, check a queued release and decide which teams should continue. Work through each case before running the checks. The simulated patches take the role of suggestions from a coding assistant. These examples do not test how often an assistant makes a mistake.

**Start here** · [Review the patch](#1-both-patches-pass) · [Check a release](#2-a-release-waits) · [Decide on rollout](#3-five-teams-one-rollout-decision) · [Run locally](#run-locally)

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
| Release | [Policy check](release_policy.py) | Run `python3 -ESB release_policy.py` to see 37 decisions. Compare a frozen approval with a fresh check. |
| Rollout | [Matched pilot](pilot.py), [decision rule](rollout.py) and [team versions](skills.py) | Try 91 accepted changes for Blue and reassess the cost. |

The pilot figures and code changes are invented. The modules illustrate separate decisions. They do not execute a connected deployment or measure a coding assistant. Keep real code and records out of this lab.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
