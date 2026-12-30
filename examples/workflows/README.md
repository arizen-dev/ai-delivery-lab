# Review a CI run in GitHub Actions

A failed test passes on retry. Do both results still reach the reviewer? Run the [offline simulation](#try-it-offline) first. It uses real pytest reports and a local stand-in for the comment endpoint.

| Copy one workflow | What the reviewer gets | Write access |
| --- | --- | --- |
| [cost-gate.yml](cost-gate.yml) | A job summary and a failing check for a breach or evidence gap | Read-only token |
| [sarif.yml](sarif.yml) | The same decision plus a seven-day SARIF artifact, including failures | Read-only token. Uses the runner artifact service |
| [pr-comment.yml](pr-comment.yml) | A job summary and an optional Markdown comment | Only the optional comment job requests pull request write access |

Use the cost gate when the job summary is enough. These SARIF findings concern a whole test run. The file has no source locations and the template archives it without requesting code scanning access.

## Connect a trusted producer

1. Place the selected YAML in `.github/workflows/` on the protected base branch. Keep [review.sh](review.sh) at `examples/workflows/review.sh` and the matching `src/ai_delivery/` package at the checkout root. The templates use Bash, Python 3.12, Git and jq on Ubuntu 24.04. No package install is needed.
2. Have a trusted job named `evidence` count attempts and upload the following files together, even after a failed test. Use one immutable artifact named `delivery-evidence-${{ github.run_attempt }}` per workflow attempt, with these files directly at the archive root. Export the independent count as the job output `attempts`. Preserve the history across reruns or pause for reconciliation.
3. Add a job like this alongside the producer. Select budgets before looking at results. Require both the producer and the review in branch policy. The examples below allow a three-cent increase, 25 ms more total time and 10 ms more per required test.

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

The wrapper accepts 1–999 numbered attempts and permits one retry. More retries hold. All three budget increases default to zero. A missing metric is unknown. A known violation still blocks the change. Review exits are `0 PASS`, `1 HOLD` and `2 INCONCLUSIVE`. Actions shows either nonzero result as a failed step. A missing artifact or broken runner also blocks review. Inspect the reason before retrying.

Keep the workflow, count, policies and evidence producer under independent control. Checking hashes cannot detect a producer that rewrites both the evidence and its bindings. The review checks out the base for a pull request. For other events use a trusted ref. Protect the caller and reusable workflow too, since an editable caller can bypass the review. Keep raw XML and build artifacts within the intended audience.

**Optional PR comment.** The comment workflow defaults to `post_comment: false`. Use the cost gate for callers that cannot grant write permission to a nested job. For an authorized same-repository pull request, select `pr-comment.yml`, add `pull-requests: write` to the calling job's permissions and set `post_comment: true`. Only the separate job can post. It receives the generated body, performs no checkout and skips forks and workflow reruns. A fresh workflow run can create another comment. After an ambiguous response, inspect the PR before starting another run. Never give PR code a write token.

## Try it offline

From the repository root, use [Capture one run](../../TRACE.md#capture-one-run) to set `r`. Use an environment with PyYAML 6 for this simulation. The workflows themselves do not import PyYAML.

```bash
python3 -B benchmarks/workflows.py "$r"
```

Expect five decisions per template. Equality passes. One extra cent, one extra nanosecond and a green retry after a failed first attempt each hold. Removing the metrics returns inconclusive. The [simulation](../../benchmarks/workflows.py) parses the YAML, executes its review commands and captures the outgoing comment body in a temporary directory. It supplies controlled costs and elapsed times over the captured build and JUnit bindings. It checks the permission and event conditions as text. Artifact transport, hosted expression evaluation and token permissions still need a separately authorized Actions run.
