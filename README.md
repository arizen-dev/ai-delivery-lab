# AI Delivery Lab

Engineering leads, reviewers and platform owners can use these offline exercises to decide how much work an assistant can take on. What evidence lets a team ship a change, and what should make it stop? This field reference follows software from a user problem through design, review, release and production recovery.

**Build with AI** when an assistant helps deliver software. A reviewer can inspect a proposed patch before anyone uses it. **Ship an AI feature** when a model affects a customer outcome, even through a nightly batch or a human review queue. Its behavior also needs evaluation on new inputs, a fallback and a way to turn it off. A project can need both tracks.

[Engineering map](docs/map.md) · [Hands-on field guide](FIELD_GUIDE.md) · [Team decision record](FIELD_GUIDE.md#team-decision-record)

## Run a two-team rollout

Use CPython 3.12 from the source root. No installation, model, credentials or network needed. For a workshop, [make your predictions first](FIELD_GUIDE.md#make-the-calls).

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
```

Look for `frozen ALLOW | current HOLD | renewed with scan ALLOW`. Both teams clear a new release rule. Blue then loses two accepted changes and rolls back. Coral can continue its limited trial. In the second run, Coral’s missing review bill changes its decision to `REVIEW` while its version stays at v2. [Inspect the receipts](FIELD_GUIDE.md#2-the-release-owner-checks-what-can-run-now) or [trace the default rollout and recovery](FIELD_GUIDE.md#from-approval-to-recovery).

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

**What runs here.** Python exercises use fictional patches, approvals, costs and in-memory release records. Compare saved routing actions with `python3 -ESB feature.py`. The importer explanation case is a [paper exercise](FIELD_GUIDE.md#try-a-runtime-decision). The lab performs no deployment and measures no assistant’s productivity. The [patch tests](test_decisions.py) run trusted snippets in local subprocesses. Keep untrusted code and private inputs out.

```sh
python3 -ESB -m unittest -v
```

[Review checklist](checklist.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
