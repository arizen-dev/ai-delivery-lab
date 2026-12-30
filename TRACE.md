# Can the green retry clear this change?

A repository contains two services with a file named `inputs.py`. The review service changes. Its first test run fails to import the package and a retry passes. **Which record would tell you if the green XML had been filed under both jobs?** Then decide which service needs a code owner after the rollback.

For a change from an existing project, [review a real test-only fix](#review-a-real-test-only-fix). The two exercises run independently.

## Capture one run

Use a trusted checkout or extracted source archive on Linux. Use Bash, Git, Python 3.12 with pytest and an installed [CLI](README.md). Run each command separately without automatic exit on error. Keep the directory private. JUnit can contain local paths.

```bash
work=$(mktemp -d)
r="$work/ci"
python3 -B benchmarks/review.py --monorepo "$r"
git apply --numstat < "$r/change.patch"
```

Stop if capture failed. The [producer](benchmarks/review.py) changes a disposable copy of the timestamp parser. Git should report one insertion and one deletion in `services/review/src/ai_delivery/inputs.py`. Only this service goes into the ZIP. A separate CI record binds each result to the patch, archive and XML bytes.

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

Open the new `review.html` offline. The patch counts apply to the change as a whole. Choose **Show findings only** to locate the first failure. Expand its row, then clear the filter to compare both attempts. The filter leaves the overall decision and declared report count intact.

**Required passed** counts tests that passed in the baseline and passed again. **Lost passes** separates missing, failed and skipped cases. A new test cannot replace a missing one. **Max time change** shows the largest signed difference among comparable required tests. Check how many have both timings before relying on that number.

<details>
<summary>Check the decision and the record that changed it</summary>

| Observation | Evidence | Exit |
| --- | --- | ---: |
| Original attempts | The first failed. The green retry covers the same single test. | HOLD 1 |
| Copy XML and its binding | One report appears twice. The second job remains unverified. | INCONCLUSIVE 2 |
| Substitute only the retry XML | The first job’s retained digest contradicts the substituted bytes. | HOLD 1 |
| Truncate restored XML | The report cannot be parsed and its digest differs from the original. | HOLD 1 |
| Protect the review service | Even the rollback touches the protected file. Ask its owner. | HOLD 1 |
| Protect only the worker service | The same filename under a different service is outside that rule. | PASS 0 |
| Original rollback | All 16 required tests pass on the restored build. | PASS 0 |

</details>

The rehearsals leave every original file intact. In a real incident recover the original records from trusted CI, check distinct job IDs and repeat the review without injection. The [binding check](ARCHITECTURE.md#review-every-attempt) cannot detect a coordinated replacement of all trusted evidence. Keep the required path policy in force. A pass here never grants permission to merge.

## Review a real test-only fix

Retrieval Replay’s [installed test run failed](https://github.com/arizen-dev/retrieval-replay/actions/runs/52598401898) when Python could no longer find a benchmark module. The [fix](https://github.com/arizen-dev/retrieval-replay/commit/65e481f91ab8be98db9aa351dafe835962a61b4c) changed only `tests/test_drift.py`. The [next run passed](https://github.com/arizen-dev/retrieval-replay/actions/runs/52603853331). If that test file requires its owner’s review, what does the green run settle?

Use the installed `ai-delivery` command, Bash, Git, tar, Python 3.12 and uv with `uv_build==0.13.5` and `pytest==9.2.0` cached. Set `REPLAY_CLONE` to a trusted local Retrieval Replay clone containing both commits. Run from this lab’s source directory.

```bash
work=$(mktemp -d)
bash benchmarks/installed_ci.sh "${REPLAY_CLONE:?Set REPLAY_CLONE to the local clone}" "$work/incident"
```

The [script](benchmarks/installed_ci.sh) exports the pinned revisions without changing either checkout. It runs both test files against one installed wheel. The hosted check used unittest. This local replay uses pytest to produce new JUnit reports. It does not download the hosted logs.

<details>
<summary>Check the import failure and the two decisions</summary>

The old tests passed from the working directory. With Python’s isolated mode, collection stopped before those tests ran. The fixed file loaded the benchmark explicitly. All four original test identities passed in isolation.

Open `incident/evidence.html` and `incident/owner.html`. Both show one file, eight additions, two removals and four required passes. The first review checks the recorded evidence and exits 0. Adding the protected path alone changes the result to HOLD, exit 1. Ask the owner to inspect the test edit. The demonstration itself exits 0 when both predictions match.

The protected path is a policy you supply for this comparison. The failed parent and fixed child are different revisions, so they cannot count as retries of the same build.

</details>
