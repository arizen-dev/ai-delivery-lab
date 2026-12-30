# Can the green retry clear this change?

The first job couldn’t import a package. Its retry passed. Someone saved the green report twice. **Can you tell which job it belongs to?**

In this example, the review and worker services both have a file named `inputs.py`. Only one changes. You’ll see how the original CI record and the full file path change the review.

For a published incident, [inspect the test-only fix](#review-a-real-test-only-fix). It runs independently of this example.

## Capture one run

Start at the root of a trusted checkout or unpacked source archive. Use Linux, Bash, Git, Python 3.12 with pytest and the [installed CLI](README.md#follow-a-pull-request). Run commands separately with automatic exit on error disabled. Keep JUnit files private because they can contain local paths.

```bash
work=$(mktemp -d)
r="$work/ci"
python3 -B benchmarks/review.py --monorepo "$r"
git apply --numstat < "$r/change.patch"
```

Stop if capture fails. The [script](benchmarks/review.py) edits a temporary copy of the timestamp parser. Expect one insertion and one deletion in `services/review/src/ai_delivery/inputs.py`. Only the review service goes into the ZIP. CI records the digests of the patch, archive and XML for each attempt. That record is the **binding**.

## Compare the records

```bash
attempts() {
  ai-delivery review-pr "$r/change.patch" "$r/retry.xml" --format github \
    --earlier "$r/first.xml" "$r/first.json" --attempts 2 --max-retries 1 \
    --baseline "$r/retry-baseline.xml" --binding "$r/retry.json" \
    --artifact "$r/build.zip" --max-slowdown-ms 1000 "$@"
}
rollback() {
  ai-delivery review-pr "$r/rollback.patch" "$r/restored.xml" --format github \
    --attempts 1 --baseline "$r/baseline.xml" --binding "$r/restored.json" \
    --artifact "$r/baseline.zip" --max-slowdown-ms 1000 "$@"
}
attempts --html "$work/review.html"
attempts --inject copy-latest
attempts --inject spoof-retry
rollback --inject corrupt-junit
rollback --protect services/review/src/ai_delivery/inputs.py
rollback --protect services/worker/src/ai_delivery/inputs.py
rollback
```

Open `review.html` offline. Choose **Show findings only**, expand the failed attempt and clear the filter to see the retry beside it. The patch totals, declared report count and overall decision stay visible.

- **Required passed** counts the tests that passed both times.
- **Lost passes** groups missing, failed and skipped tests. A new test cannot replace a missing one.
- **Max time change** shows the largest signed difference. Check how many required tests have two timings before relying on it.

<details>
<summary>Which record changes the decision?</summary>

| Observation | Evidence | Exit |
| --- | --- | ---: |
| Original attempts | The first failed. The green retry covers the same single test. | HOLD 1 |
| Copy XML and its binding | The same report appears twice. One attempt remains unverified. | INCONCLUSIVE 2 |
| Substitute only the retry XML | The first job’s retained digest contradicts the substituted bytes. | HOLD 1 |
| Truncate restored XML | The report cannot be parsed and its digest differs from the original. | HOLD 1 |
| Protect the review service | Even the rollback touches the protected file. Ask its owner. | HOLD 1 |
| Protect only the worker service | The same filename under a different service is outside that rule. | PASS 0 |
| Original rollback | All 16 required tests pass on the restored build. | PASS 0 |

</details>

The original files stay intact. For a real incident, recover both records from CI, verify distinct job IDs and rerun without injection. The [binding check](ARCHITECTURE.md#review-every-attempt) cannot detect someone replacing all the evidence together. The protected path still needs its owner’s approval.

## Save a CI decision

[Choose a job summary, SARIF file or optional PR comment](examples/workflows/README.md). Each format carries the decision for the entire change.

Use the [capture](#capture-one-run) and [shell functions](#compare-the-records) from the same shell. The retry has a passing final report. Its comment should still show the first failure.

```bash
retry_code=0
attempts --format pr-comment --metrics "$r/retry-metrics.json" \
  --max-latency-increase-ms 10000 > "$r/retry-comment.json" || retry_code=$?
restored_code=0
rollback --format sarif --metrics "$r/restored-metrics.json" \
  --max-latency-increase-ms 10000 > "$r/restored.sarif" || restored_code=$?
python3 - "$r" "$retry_code" "$restored_code" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
comment = json.loads((root / "retry-comment.json").read_text())
run = json.loads((root / "restored.sarif").read_text())["runs"][0]
for record, code in zip((comment, run["properties"]), sys.argv[2:], strict=True):
    if record["exit_code"] != int(code) or record["rehearsal"] is not None:
        raise SystemExit("Stop and reconcile the records")
    print(record["verdict"], code, [r["verdict"] for r in record["reports"]])
PY
```

Expect `HOLD 1 ['HOLD', 'PASS']` on the retry. Its first attempt failed. The rollback should give `PASS 0 ['PASS']` on a comparable worker. Inspect any overrun before drawing a conclusion. The ten-second allowance accommodates local variation in this exercise. Choose your actual limit before the run.

The comment’s `body` contains the Markdown table. SARIF records violations as errors and gaps as warnings for the whole run. Some viewers hide findings without source locations. Read `runs[0].properties.verdict` and preserve the exit code even if the viewer looks empty. Both formats stay local.

### Measure cost and elapsed time

The clock runs from the first pytest launch to the last exit, including the wait between attempts. These local runs incur no external provider charge. Machine time and staff time still cost money. See `retry-metrics.json` for a complete record.

| Record | Match to the inspected files | Required measures |
| --- | --- | --- |
| `baseline` | `junit_sha256` for the required suite | `cost_cents` and `latency_ns` |
| `current` | `patch_sha256`, `artifact_sha256` and a list `junit_sha256` in supplied attempt order, last report last | Same measures over **all** attempts |

Use exactly these fields and lowercase SHA-256 digests. Both measures are integers from zero through 2⁵³ − 1. Use comparable bills in USD cents. Take one elapsed interval in nanoseconds to avoid counting parallel time twice. Leave unknown cost missing. Protect the export and attempt inventory independently. A matching digest cannot tell you whether the exporter omitted a charge or a job.

With `--metrics`, the allowed increases default to zero. Set `--max-cost-increase-cents` and `--max-latency-increase-ms` as needed. Equality passes. A one-cent or one-nanosecond excess holds even when the other measure is missing. The existing `--max-slowdown-ms` still checks each required test independently.

Keep the exit code. A known violation or digest mismatch gives `HOLD 1`. A missing measure, file or invalid record alone gives `INCONCLUSIVE 2`. A comparable run inside the limits gives `PASS 0`. Invalid arguments can exit 2 without JSON. Check that the report is fresh and the rehearsal flags are off.

## Review a real test-only fix

Retrieval Replay’s [installed test run failed](https://github.com/arizen-dev/retrieval-replay/actions/runs/52598401898) when Python could no longer find a benchmark module. The [fix](https://github.com/arizen-dev/retrieval-replay/commit/65e481f91ab8be98db9aa351dafe835962a61b4c) changed only `tests/test_drift.py`. The [next run passed](https://github.com/arizen-dev/retrieval-replay/actions/runs/52603853331). If that test file requires its owner’s review, what does the green run settle?

Use the installed `ai-delivery` command, Bash, Git, tar, Python 3.12 and uv with `uv_build==0.13.5` and `pytest==9.2.0` cached. Set `REPLAY_CLONE` to a trusted local Retrieval Replay clone containing both commits. Run from this lab’s source directory.

```bash
work=$(mktemp -d)
bash benchmarks/installed_ci.sh "${REPLAY_CLONE:?Set REPLAY_CLONE to the local clone}" "$work/incident"
```

The [script](benchmarks/installed_ci.sh) exports both revisions and leaves the checkouts untouched. It runs the original and corrected tests against one installed wheel. The hosted check used unittest. The local run uses pytest to produce new JUnit reports.

<details>
<summary>Check the import failure and the two decisions</summary>

The old tests passed from the working directory. With Python’s isolated mode, collection stopped before those tests ran. The fixed file loaded the benchmark explicitly. All four original test identities passed in isolation.

Open `incident/evidence.html` and `incident/owner.html`. Both show one file, eight additions, two removals and four required passes. The evidence check exits 0. Protecting the test file changes the review to `HOLD`, exit 1. Its owner still needs to inspect the edit. The demonstration itself exits 0 when both predictions match.

The protected path is a policy supplied for this comparison. The failed parent and fixed child are different revisions. Count them as separate builds.

</details>
