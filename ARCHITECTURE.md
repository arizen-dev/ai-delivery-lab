# Check a real change

Yesterday’s suite passed. Today’s suite also passed, but one required test never ran. Compare the test identities in the two reports to find the loss. Check the patch as well. A rename can move a protected file out of view.

Start from a trusted checkout. Set `BASE` to the approved revision, `OUT` to a fresh private directory outside the repository and `PROTECTED_FILE` to the path you care about. In a separate clean checkout of `BASE`, save the passing suite as `$OUT/base.xml`. Use the same test selection and environment below. Run code only from revisions you trust.

```sh
git diff --no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/ \
  "$BASE" HEAD > "$OUT/change.diff"
python3 -m pytest --junitxml="$OUT/current.xml"
ai-delivery check-change "$OUT/change.diff" "$OUT/current.xml" \
  --baseline "$OUT/base.xml" --protect "$PROTECTED_FILE"
```

Use paths relative to the repository root. Repeat `--protect` for each protected path or omit it if none apply. Without `--baseline`, you can see current failures and protected edits but cannot identify a lost test. Keep the runner’s own exit status.

## Check the exact build

The same commit can produce two different packages. Which one did CI test?

1. The reviewer keeps the approved package (`approved.zip`) and a separate, fully passing JUnit report (`base.xml`). Each required test has an exact `classname` and `name`. The next run can add tests.
2. The CI job tests `tested.zip` and saves its exit status. In that trusted job, set `OUT` to the export directory. Record the three digests below and protect the record outside the patch. Missing records need to come from CI. Rebuilding them from an author’s replacement files would defeat the check.

```sh
python3 -ESB - "$OUT" <<'PYTHON'
import hashlib, json, sys
from pathlib import Path

root = Path(sys.argv[1])
def digest(name):
    with (root / name).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

record = {"patch_sha256": digest("change.diff"),
          "junit_sha256": digest("current.xml"),
          "artifact_sha256": digest("tested.zip")}
(root / "ci.json").write_text(json.dumps(record), encoding="utf-8")
PYTHON
```

3. In the review environment, [install the CLI](README.md#follow-a-pull-request). Point `OUT` at the preserved files. Supply the reviewer’s independent `approved.zip` alongside the CI record.

```sh
ai-delivery check-change "$OUT/change.diff" "$OUT/current.xml" \
  --baseline "$OUT/base.xml" --binding "$OUT/ci.json" --artifact "$OUT/approved.zip"
```

The build check needs `--binding`, `--artifact` and `--baseline` together. Omit the first two and build identity goes unchecked. Each digest has 64 lowercase hexadecimal characters.

| Result | What to do |
|---|---|
| `HOLD` (1) | Investigate a byte mismatch or a lost required test. A known loss still blocks the change when a digest is missing. |
| `INCONCLUSIVE` (2) | Recover missing evidence. Supplying the current XML as its own baseline also leaves the decision open. |
| `PASS` (0) | The supplied bytes and test results agree with the trusted inputs. Keep the release decision separate. |

Keep the files stable during the check. The tool reads the archive without unpacking it. It cannot verify the CI issuer, establish what ran or prove that a patch produced that archive. A copied baseline also needs an independent source.

## Follow the evidence

1. [The CLI](src/ai_delivery/cli.py) accepts UTF-8 patches, XML and JSON up to 16 MiB per file. [The parser](src/ai_delivery/change.py) asks Git for NUL-delimited change statistics in a temporary directory. It never applies the patch. Keep the usual `a/` and `b/` prefixes so the reverse lookup for renames preserves the full path.
2. JUnit XML must have a suite or suites root. The reader rejects document type declarations, compares declared totals with named cases and distinguishes skipped, failed and passing results. It accepts nested suites and checks for duplicate identities. Test output and case names stay out of the summary.
3. A protected edit, current failure or lost pass blocks the change. Skipping a previously passing test counts as a loss. A known violation takes priority over a separate gap.

Compare exports from the same project and scope. Even if every name matches, a reviewer still needs to check whether an assertion got weaker. See [where the check stops](TRADEOFFS.md).

## Try a smaller green run

Use a fresh private `OUT` directory and a `BASE` that differs from HEAD. Generate the patch as above, then leave one case out of the second run.

```sh
python3 -m pytest test_change.py --junitxml="$OUT/base.xml"
python3 -m pytest test_change.py -k 'not test_observed_veto' --junitxml="$OUT/current.xml"
ai-delivery check-change "$OUT/change.diff" "$OUT/current.xml" --baseline "$OUT/base.xml"
```

<details>
<summary>Check the result and restore the control</summary>

Both jobs finish green. One named case disappears. The comparison holds the second run. Restore the original selection, regenerate the current XML and rerun the comparison. With all named tests passing, the hold clears.

</details>

## Review every attempt

For [one build and one test selection](LEARN.md#level-4-review-an-automated-change), give the reviewer the latest XML and binding plus `--earlier XML BINDING` for each earlier attempt, oldest first. Take `--attempts` from the CI job inventory. Counting downloaded files would hide an omitted attempt.

The checker applies the same patch, build, required suite and optional protected paths to every attempt. Set `--max-retries` to the permitted number of additional attempts (default zero). `--max-slowdown-ms` is a nonnegative integer allowance **per required case**. It compares each recorded JUnit `time` in seconds with that case’s baseline. Durations accept up to 12 integer digits and nine decimal places. Equality is within budget. A single measured overrun, known failure or protected change holds the review even when other evidence is missing.

A missing duration, byte-identical XML or inconsistent attempt count leaves the review inconclusive unless a known violation blocks it. The CI owner keeps the runner status, inventory and bindings. The comment shows counts and reasons without source code, test names or captured output.

**Why keep the original records?** Removing an optional timestamp from a green report changes its digest. Substitute that report for the first failed attempt and the original binding catches it. Rebuilding the binding from the substitute can produce a false pass. If a job cannot be matched to the protected history, pause the review.

### From CI records to a review

```text
protected attempt count + ordered report and binding pairs
                         |
             optional in-memory rehearsal
                         |
       check each against the same patch, build and suite
                         |
          retain violations and evidence gaps
                         |
         +---------------+-----------------+
    detailed Markdown   Actions table     offline HTML
```

The [Actions example](LEARN.md#summarize-the-attempts-in-github-actions) writes a compact Markdown table to stdout. Add `--html NEW_FILE` to inspect counts and timings offline.

The [offline report](TRACE.md#compare-the-records) uses the same observations and order as the terminal. It leaves out paths, test names, XML and raw failure text. The header covers the whole patch. Each row compares one attempt with the baseline. The checker compares durations in integer nanoseconds before displaying milliseconds. Filtering the table leaves the decision unchanged.

**If the report fails to save**, check the exit code before opening any file at the destination. A partial page could show PASS above an empty report. The writer closes the file in a private directory beside the destination, then creates a hard link at the requested name. It leaves occupied names alone. On filesystems without hard links, use the terminal result or choose a fresh name on a compatible filesystem.

A detected save failure preserves exit 1 for a known violation. Otherwise it returns 2. Killing the process can leave a private staging directory. This protects readers during a save and offers no guarantee after power loss.

[Rehearse a missing report](LEARN.md#rehearse-a-missing-report) with all declared pairs present and at least two attempts. `--inject drop-first` omits the first pair. `--inject copy-latest` replaces the first pair with a copy of the last. Both keep the original attempt count and budgets. Compare with the ordinary review before making a decision. A fresh export of one job can still have different bytes. Only the CI owner can establish that two jobs ran.

[Compare two substitutions](TRACE.md#compare-the-records). With at least two attempts, `--inject spoof-retry` pairs the final XML with the first binding. With one or more, `--inject corrupt-junit` removes the last non-whitespace character of the final XML before hashing and parsing. Both leave disk files intact. A parse error alone leaves a gap. A contradiction with the retained digest still blocks the change.

Use `--protect` with the full Git path, including any service directories. For example, protecting `services/review/src/ai_delivery/inputs.py` leaves the worker service’s copy out of scope. The checker cannot determine whether a caller supplied the organization’s complete protected list.
