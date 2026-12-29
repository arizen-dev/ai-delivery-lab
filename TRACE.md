# Can the green retry clear this change?

A repository contains two services with a file named `inputs.py`. The review service changes. Its first test run fails to import the package and a retry passes. **Which record would tell you if the green XML had been filed under both jobs?** Then decide which service needs a code owner after the rollback.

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
attempts
attempts --inject copy-latest
attempts --inject spoof-retry
rollback --inject corrupt-junit
rollback --protect services/review/src/ai_delivery/inputs.py
rollback --protect services/worker/src/ai_delivery/inputs.py
rollback
```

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
