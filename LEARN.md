# Can this pull request move forward?

Eight tests passed on a pull request. Last week the same service ran 16. The edit changes how the service counts review time across time zones. Is the smaller run enough to merge?

The lab makes the edit in a temporary copy. You get a real Git patch, two ZIP archives and fresh pytest reports. The change is deliberate.

You’ll compare the retry with the full run to decide whether to merge or ask for another test run.

Use Linux, Git and Python 3.12 with pytest installed. The reference run used pytest 9.2.0. Start at the repository root and keep one shell open. Run commands separately with automatic exit on error disabled. Here, `0` means pass, `1` means hold and `2` means more evidence is needed.

[Changes since v0.5](CHANGELOG.md#migration-from-v05)

## Level 1 Basic

Allow about five minutes. The team requires a code owner to review edits to `src/ai_delivery/inputs.py`. Every test that passed before the change must still pass.

The [capture script](benchmarks/review.py) tests unpacked builds. If it fails, stop there. Keep the output private because JUnit XML can include local paths.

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

Git shows one insertion and one deletion in the protected file. The report says `passed 8`. The other eight required passes are missing. Either finding warrants `HOLD`. Ask the owner to check the time zone conversion and request the full run.

</details>

## Level 2 Real Git and JUnit inputs

Two reports can both be genuine and describe different packages. Here the CI record ties three files to a single run. Compare the retry with the full suite on the same ZIP.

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
<summary>Why one test passes and the full run fails</summary>

The retry passes its only test. The larger suite fails one of 16. The edit replaces the time zone label instead of converting the instant, stretching a four-hour interval to five. Keep the change on hold.

A skip can leave pytest green. Skipping a required pass triggers `HOLD`. A skip outside the required set leaves the result `INCONCLUSIVE` unless another finding blocks the change.

The selected run uses `test_change.py`. The full comparison adds `test_inputs.py`. For your own patch, [save the required tests independently](ARCHITECTURE.md) and [check the build](ARCHITECTURE.md#check-the-exact-build). Protect the CI record separately. Someone able to replace both the record and the files could make them agree.

</details>

## Level 3 Failure and recovery

The team restores the original ZIP. The green retry was for the edited build. Compare reusing that report with running the tests on the restored build.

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

The first attempt could not import the unpacked package. Fixing the import path let the same test pass on the same ZIP. The two records explain the failure. The green retry alone would leave you guessing whether the test was flaky.

</details>

## Level 4 Review an automated change

The automated author requests a merge. CI lists two attempts. The team allows one retry and up to 1,000 ms of extra time per required test. Compare the review with both reports against the review with only the retry.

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

The draft starts with `Pull request evidence · HOLD`. Report 1 failed. Report 2 passed. Remove report 1 while declaring two attempts and the decision becomes `INCONCLUSIVE`, provided the retry meets its time limit. A measured overrun still blocks the change.

Run both test files here. Selection saved eight test executions but missed the time zone regression. One example cannot tell you how often that will happen. Keep [ordinary CI](TRADEOFFS.md#when-not-to-use-this) when it already protects the same evidence.

</details>

The [review command](ARCHITECTURE.md#review-every-attempt) writes a local draft. The release owner still needs [current authority and a recovery plan](docs/release.md).

### Summarize the attempts in GitHub Actions

A reviewer should be able to see the failed attempt alongside the green retry. Preview the job summary from the same two reports.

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

The first row fails, the second passes and the review exits 1. Removing the earlier report leaves one of two attempts and normally exits 2. Rows follow input order. Confirm job IDs and the expected count in the protected CI history.

To [show the Markdown on the workflow run](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary), append stdout with `>> "$GITHUB_STEP_SUMMARY"` as the last command of a trusted step. Preserve its exit status. Use an installed reviewer from a trusted revision and independent CI records. The summary omits XML, logs and patches. The command posts no comment.

### Rehearse a missing report

What if the first report goes missing and someone files the green report twice? Start with both reports and the original count of two attempts.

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

The first two runs change the report list in memory. The files on disk stay intact, so the third run can still find the original failure. A repair needs a fresh test on the corrected build.

</details>

Use a new private filename for each report. HTML shows counts and reasons without paths, test names or raw payloads. A failed save writes an error to stderr. A known violation still exits 1. Otherwise the save failure exits 2.

### Check which evidence survived

If you still have the first job’s original digest, you can tell a substituted XML file from a missing report. [Try both in a repository with two services](TRACE.md). The same trace shows why protecting a filename alone can point to the wrong service.
