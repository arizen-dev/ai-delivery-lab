# Can this pull request move forward?

An edit to the timestamp parser changes how review time is calculated. Test the edit, find out which checks ran and decide what to tell the author. You will work with a Git patch, two ZIP archives and fresh pytest reports from this checkout.

Use Linux, Git and a Python 3.12 environment with pytest installed. The reference run used pytest 9.2.0. Start at the repository root and keep the same shell open. Run each command separately with automatic exit on error disabled. A deliberate hold exits 1. Incomplete evidence exits 2. A pass exits 0 for the supplied check.

Already using the CLI? [Compare the new reporting options with the v0.5 workflow](CHANGELOG.md#migration-from-v05).

## Level 1 Basic

**Five minutes.** The rule under review counts elapsed time between timestamps, including offsets. A change to `src/ai_delivery/inputs.py` needs the code owner's review and all previously passing tests. Eight selected tests are green. What would you check before approving?

The [producer](benchmarks/review.py) edits a disposable copy of the parser. It runs tests against unpacked builds and keeps the reports private. Stop if the producer fails. JUnit XML can include local paths.

```sh
export PYTHONPATH="$PWD/src"
work=$(mktemp -d)
d="$work/ci"
python3 -B benchmarks/review.py "$d" > "$work/run.log"
git apply --numstat < "$d/change.patch"
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/selected.xml" \
  --baseline "$d/baseline.xml" --protect src/ai_delivery/inputs.py
```

<details>
<summary>Compare the patch with the required tests</summary>

Git reports one insertion and one deletion in the protected file. The report shows `passed 8`, yet eight of the original 16 tests have no passing result. Expect `HOLD` on both the path and the lost checks. Ask the owner to inspect the offset conversion. This check cannot tell whether an owner has approved the edit.

</details>

## Level 2 Real Git and JUnit inputs

A job can pass on a package other than the one about to ship. Keep the CI record that connects the exact files. Which conclusion is justified if a single required test passes on a retry?

```text
Git diff ----------> patch digest    \
pytest XML --------> report digest    +-- compare with the CI record
proposed ZIP ------> build digest    /
previous green XML -> required names ---> compare outcomes ---> reviewer
```

```sh
cat "$d/retry.json"
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/retry.xml" \
  --baseline "$d/retry-baseline.xml" --binding "$d/retry.json" --artifact "$d/build.zip"
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/full.xml" \
  --baseline "$d/baseline.xml" --binding "$d/full.json" --artifact "$d/build.zip"
```

<details>
<summary>Read the two denominators</summary>

The retry passes its one required test. The larger suite fails one of 16 on the same archive. Replacing the timezone label shifts a measured interval from four hours to five. Converting the instant preserves the interval. Keep the change on hold. The digests check consistency. Someone controlling both the files and the CI record could replace both.

A green pytest run can include a skip. If that test passed in the required baseline, the lost pass means `HOLD`. A skip outside that set leaves the check `INCONCLUSIVE` unless another finding already requires a hold.

For your own change, [collect the diff and independent test baseline](ARCHITECTURE.md) and [check the build](ARCHITECTURE.md#check-the-exact-build). The selected suite here consists of `test_change.py`. The larger suite adds `test_inputs.py`. Other tests in this repository are outside that comparison.

</details>

## Level 3 Failure and recovery

A rollback restores the original ZIP. Can you reuse the green retry report? Compare that shortcut with testing the restored bytes under a fresh reversal patch.

```sh
python3 -B -m ai_delivery.cli check-change "$d/change.patch" "$d/retry.xml" \
  --baseline "$d/retry-baseline.xml" --binding "$d/retry.json" --artifact "$d/baseline.zip"
python3 -B -m ai_delivery.cli check-change "$d/rollback.patch" "$d/restored.xml" \
  --baseline "$d/baseline.xml" --binding "$d/restored.json" --artifact "$d/baseline.zip"
cat "$work/run.log"
```

<details>
<summary>Check the restored build and explain the retry</summary>

The shortcut gives `HOLD | artifact digest mismatch`. The fresh run gives `PASS` with 16 of 16 required tests restored. No deployment took place.

The first one-test attempt could not import the unpacked package. Restoring its import path made the retry pass without changing the ZIP. Keep both records and check the test environment before calling the failure random. A green retry alone cannot distinguish infrastructure trouble from an intermittent defect.

</details>

## Level 4 Review an automated change

An automated author requests a merge after the retry. CI reports two attempts. Allow one retry and at most 1,000 ms of extra time per required test against the one-test baseline. Would you merge? Predict the result if the first report goes missing.

```sh
python3 -B -m ai_delivery.cli review-pr "$d/change.patch" "$d/retry.xml" \
  --earlier "$d/first.xml" "$d/first.json" --attempts 2 --max-retries 1 \
  --max-slowdown-ms 1000 --baseline "$d/retry-baseline.xml" \
  --binding "$d/retry.json" --artifact "$d/build.zip" > "$work/review.md"
cat "$work/review.md"
python3 -B -m ai_delivery.cli review-pr "$d/change.patch" "$d/retry.xml" \
  --attempts 2 --max-retries 1 --max-slowdown-ms 1000 \
  --baseline "$d/retry-baseline.xml" --binding "$d/retry.json" --artifact "$d/build.zip"
```

<details>
<summary>Read the local review comment</summary>

The Markdown comment starts with `Pull request evidence · HOLD`. Report 1 failed, and report 2 passed. Dropping report 1 gives `INCONCLUSIVE` while CI still declares two attempts. A measured time increase above the limit also holds the change. Check the printed timings on your host.

Keep the full two-file run here. Selection saved eight test executions but missed one observed regression. This single change cannot establish how often selection will miss defects or how many minutes it saves. Use [the ordinary CI path](TRADEOFFS.md#when-not-to-use-this) when it already protects the same evidence.

</details>

The [review command](ARCHITECTURE.md#review-every-attempt) produces a local draft. It never posts a comment, approves a build or runs the proposed patch. A release owner still needs [current authority and a recovery plan](docs/release.md).

### Summarize the attempts in GitHub Actions

A reviewer sees a green retry. Which report explains why the change still needs attention? Keep the two original job records. Use the same evidence from Level 4 and preview the table in a new local file.

```sh
python3 -B -m ai_delivery.cli review-pr "$d/change.patch" "$d/retry.xml" \
  --format github --earlier "$d/first.xml" "$d/first.json" \
  --attempts 2 --max-retries 1 --max-slowdown-ms 1000 \
  --baseline "$d/retry-baseline.xml" --binding "$d/retry.json" \
  --artifact "$d/build.zip" > "$work/step.md"
result=$?
cat "$work/step.md"
printf 'Review exit %s\n' "$result"
```

The heading gives the decision for the whole change. The first row shows a failure, the second a pass. The exit code stays 1. Removing the earlier report leaves one supplied report for two declared attempts, so the review exits 2. Row numbers describe input order. Check job IDs and the expected count in the protected CI history.

In a trusted workflow, append the command's stdout with `>> "$GITHUB_STEP_SUMMARY"` as the last command of the step. Keep its exit status. [GitHub displays that Markdown on the workflow run](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary). Use the installed reviewer from a trusted revision and independent CI records. The review reads files offline and posts no pull request comment. Raw XML, logs and patches stay off the summary.

### Rehearse a missing report

A job produced two reports, but the latest one is green. Would copying that report into the first slot clear the change? Start with both reports from Level 4. Keep the original inventory of two attempts.

```sh
review_attempts() {
  python3 -B -m ai_delivery.cli review-pr "$d/change.patch" "$d/retry.xml" \
    --earlier "$d/first.xml" "$d/first.json" --attempts 2 --max-retries 1 \
    --max-slowdown-ms 1000 --baseline "$d/retry-baseline.xml" \
    --binding "$d/retry.json" --artifact "$d/build.zip" "$@"
}
review_attempts --inject drop-first --html "$work/missing.html"
review_attempts --inject copy-latest --html "$work/copied.html"
review_attempts --html "$work/observed.html"
```

<details>
<summary>Open the three offline reviews and compare report 1</summary>

| Input to the checker | Evidence available | Exit |
| --- | --- | ---: |
| Drop the first pair | One of two declared reports | 2 |
| Substitute the latest pair for the first | Two copies of the same XML | 2 |
| Keep the original pairs | A failure followed by a pass | 1 |

The first two runs are rehearsals. Each changes the list in memory and leaves the files intact. Neither recovers the missing evidence. The last run still finds the original failure. To review a repair, rerun the required suite on the repaired build with its own records.

</details>

Use a new private filename for each report. HTML keeps the counts and reasons behind the verdict. It omits paths, test names and raw payloads. If writing fails, the CLI reports the error on stderr. A known hold still exits 1. Otherwise an output failure exits 2.

### Check which evidence survived

If a passing XML file appears twice, did the first job’s original binding survive? [Run the monorepo trace](TRACE.md) to compare a copy of the entire pair with a substituted report. Then truncate a known rollback result and compare two identically named paths in different services. The same saved inputs let you remove the faults without rebuilding.
