# Review a CI run in GitHub Actions

A green retry can hide the first failure. Give the reviewer both results in the job summary. The [offline example](#try-it-offline) uses real pytest reports and saves the proposed comment locally.

| Copy one workflow | What the reviewer gets | Write access |
| --- | --- | --- |
| [cost-gate.yml](cost-gate.yml) | A job summary and a failing check for a breach or evidence gap | Read-only token |
| [sarif.yml](sarif.yml) | The same decision plus a seven-day SARIF artifact, including failures | Read-only token. Uses the runner artifact service |
| [pr-comment.yml](pr-comment.yml) | A job summary and an optional Markdown comment | Only the optional comment job requests pull request write access |

Choose the cost gate if the summary is enough. Use SARIF to keep a machine-readable record of the run. The file has no source locations and the template archives it without requesting code scanning access.

**Which files need an owner’s review?** All three templates call [review.sh](review.sh) without a protected path. A patch can pass all 16 tests and change a file you meant to block. In the reviewed base-branch copy of `review.sh`, add this line immediately before `--max-retries` in the `review-pr` command.

```bash
    --protect src/ai_delivery/inputs.py \
```

Check the same passing rollback with and without that line. A patch touching exactly `src/ai_delivery/inputs.py` should switch from `PASS` (0) to `HOLD` (1) with `protected file changed`. Protecting only `fixtures/data.txt` should leave it green. For the [monorepo example](../../TRACE.md#capture-one-run), include the full `services/review/` prefix.

Keep the path list under base-branch review, outside PR-supplied evidence. The flag checks the patch. Enforce required checks and owner approvals separately in branch protection.

## Connect a trusted producer

1. Put the chosen YAML in `.github/workflows/` on the protected base branch. Keep [review.sh](review.sh) at `examples/workflows/review.sh` and the matching `src/ai_delivery/` package at the root. The templates use Bash, Python 3.12, Git and jq on Ubuntu 24.04. They need no package install.
2. Have a trusted job named `evidence` count attempts and upload the following files together, even after a failed test. Use one immutable artifact named `delivery-evidence-${{ github.run_attempt }}` per workflow attempt, with these files directly at the archive root. Export the independent count as the job output `attempts`. Preserve the history across reruns or pause for reconciliation.
3. Require both the producer and the review in branch policy. Choose budgets before the run. The job below allows three extra cents, 25 ms more for the whole run and 10 ms more per required test.

```yaml
  delivery:
    needs: evidence
    if: ${{ !cancelled() }}
    permissions:
      contents: read
    uses: ./.github/workflows/cost-gate.yml
    with:
      attempts: ${{ fromJSON(needs.evidence.outputs.attempts || '0') }}
      max_cost_increase_cents: 3
      max_latency_increase_ms: 25
      max_slowdown_ms: 10
```

| Evidence file | Producer responsibility |
| --- | --- |
| `change.patch`, `build.zip` | Exact Git diff and the archive approved for this review. The checker hashes the archive without unpacking it. |
| `baseline.xml` | Separately retained, passing JUnit suite with per-test durations |
| `1.xml`, `1.json`, then `2.xml`, `2.json` and so on | Each JUnit report and its [protected binding](../../ARCHITECTURE.md#check-the-exact-build) in attempt order |
| `metrics.json` | [Whole-run record](../../TRACE.md#save-a-ci-decision) bound to that baseline, patch, build and ordered list of report digests |

The wrapper accepts 1–999 numbered attempts and permits one retry. More retries block the change. All three budget increases default to zero.

Actions marks either nonzero result as a failed step. Read the verdict to decide what to do. `HOLD` (1) means a known violation, even if a different measure is missing. `INCONCLUSIVE` (2) means evidence is missing or invalid. `PASS` (0) means the supplied checks passed. A broken runner or missing artifact also blocks the review.

Protect the workflow, its caller, the producer and the independent attempt count. An author who can replace a report and its digest can make the two agree. On pull requests the review checks out the base. Use a trusted ref for other events. Limit access to the raw XML and build artifacts.

**Posting a comment is optional.** The default is `post_comment: false`. For an authorized same-repository pull request, select `pr-comment.yml`, grant the calling job `pull-requests: write` and set `post_comment: true`. If a nested job cannot receive that permission, use the cost gate.

Only the separate comment job can post. It receives the generated body, performs no checkout and skips forks and workflow reruns. Never give PR code a write token. A fresh workflow run can create another comment, so check the PR first if the previous response was ambiguous.

## Try it offline

From the repository root, use [Capture one run](../../TRACE.md#capture-one-run) to set `r`. Use an environment with PyYAML 6 for this simulation. The workflows themselves do not import PyYAML.

```bash
python3 -B benchmarks/workflows.py "$r"
```

Each template faces the same five cases. Equality passes. An extra cent, an extra nanosecond or a green retry after a failed attempt each give `HOLD`. Missing metrics give `INCONCLUSIVE`.

The [simulation](../../benchmarks/workflows.py) parses the YAML, runs its review commands and captures the comment in a temporary directory. It supplies controlled costs and times for the captured build. It checks permission and event conditions as text. Artifact transport, hosted expressions and token permissions need a separate authorized Actions run.
