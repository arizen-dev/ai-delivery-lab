# Check a real change

A green job can run fewer tests than the previous job. To tell which disappeared, keep the old report and match each test by its class and name. To check a move, inspect both the source path and destination.

From the repository root, use a trusted base revision and save the complete diff outside the checkout. Use the same test selection and environment for both revisions. Collect the baseline report on the base in a separate clean checkout. Use the actual suite for the change under review. Only run code you trust.

```sh
git diff --no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/ \
  "$BASE" HEAD > "$OUT/change.diff"
python3 -m pytest --junitxml="$OUT/current.xml"
ai-delivery check-change "$OUT/change.diff" "$OUT/current.xml" \
  --baseline "$OUT/base.xml" --protect "$PROTECTED_FILE"
```

Set `PROTECTED_FILE` to an exact repository-relative path, or omit the option. Repeat it to cover multiple files. Without `--baseline`, the command above only checks the observed run and protected paths. It cannot say which tests disappeared. Preserve the runner's exit status independently.

## Check the exact build

Use this check when the package can change after review. A green report from one archive cannot clear a different archive built from the same commit.

1. Before the run, have the reviewer preserve a separate, fully passing JUnit report for the required suite (`base.xml`) and the approved package (`approved.zip`). Each required test is identified by its exact JUnit `classname` and `name`. The current run may include extra tests.
2. Have trusted CI retain the exact diff, current JUnit XML and the digest of the package it actually tested. Keep its record outside the proposed change. The following producer example assumes the trusted job has already tested `tested.zip` and retained its exit status. Set `OUT` to that job's export directory. Keep the inputs unchanged and protect the resulting record from later edits. If evidence is missing, recover the original job record. Reconstructing it from files supplied by the change author would defeat the check.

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

3. In the review environment, set `OUT` to the directory containing the preserved inputs. Supply the reviewer’s approved file independently of CI's record. Install the [CLI](README.md) first.

```sh
ai-delivery check-change "$OUT/change.diff" "$OUT/current.xml" \
  --baseline "$OUT/base.xml" --binding "$OUT/ci.json" --artifact "$OUT/approved.zip"
```

Supplying either `--binding` or `--artifact` enables the build check. It requires both options and `--baseline`. Each digest is 64 lowercase hexadecimal characters. A byte mismatch or a lost required test gives `HOLD` (1). Missing evidence alone gives `INCONCLUSIVE` (2). A lost test still holds when the artifact digest is unavailable. Reusing the current XML file as its own baseline is inconclusive. Keep the approved suite under separate control because a copied report cannot establish independence.

A `PASS` (0) means the supplied bytes and test results agree with the trusted inputs. The checker streams the binary artifact without extracting it. It cannot authenticate the CI job, establish which bytes the runner executed, verify that a patch produced the archive or authorize deployment. Keep the inputs stable during the check. Omitting both new options leaves build identity unchecked.

## Follow the evidence

1. [The command](src/ai_delivery/cli.py) limits each UTF-8 patch, XML or JSON file to 16 MiB. [The parser](src/ai_delivery/change.py) asks Git for NUL-delimited change statistics in a temporary directory. It never applies a patch. Renames also need a reverse lookup. A patch without standard prefixes could lose a directory in that lookup, so regenerate it.
2. JUnit XML must have a suite or suites root. The reader rejects document type declarations, compares declared totals with named cases and distinguishes skipped, failed and passing results. It accepts nested suites and checks for duplicate identities. Test output and case names stay out of the summary.
3. Exit 1 means `HOLD` on a protected change, current failure or loss of a previous passing case. A skipped case that passed before also counts as a loss. Exit 2 means `INCONCLUSIVE` for ambiguous evidence with no known veto. Exit 0 means the observed checks passed. A known veto survives another missing input.

The check assumes trusted exports from the same project and scope. Git reports a path, not whether an edit is safe. A name match cannot detect weakened assertions. A report alone cannot prove the identity of the deployed binary. See [trade-offs](TRADEOFFS.md).

## Try a smaller green run

On this checkout, set `OUT` to a new private directory and generate the patch as above with a base that differs from HEAD. What should happen when a green job skips collecting one test?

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

Use the [local Markdown review](LEARN.md#level-4-review-an-automated-change) for retries of one selection on one build. Supply the latest XML and binding as for `check-change`. Repeat `--earlier XML BINDING` in chronological order for all preceding attempts. Set `--attempts` from the CI run inventory, independently of the files you downloaded. Keep unrelated test selections separate.

The checker applies the same patch, build, required suite and optional protected paths to every attempt. Set `--max-retries` to the permitted number of additional attempts (default zero). `--max-slowdown-ms` is a nonnegative integer allowance **per required case**. It compares each recorded JUnit `time` in seconds with that case’s baseline. Durations accept up to 12 integer digits and nine decimal places. Equality is within budget. A single measured overrun, known failure or protected change holds the review even when other evidence is missing.

A missing duration, byte-identical XML or inconsistent attempt count leaves the review inconclusive unless a hold takes precedence. Keep the runner status, inventory and binding with the CI owner. The comment shows counts and reasons without including source, test names or captured output.

**Why keep the original records?** Removing an optional suite timestamp from a green report changes its digest. Substituting that export for the first failed attempt gives `HOLD` against the original CI binding. Regenerating the binding from the replacement can produce a misleading `PASS`. Match each entry to its own job in the protected history. Pause if the CI owner cannot establish which attempts actually ran.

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

Use [the Actions example](LEARN.md#summarize-the-attempts-in-github-actions) for a compact job summary. The command writes Markdown to stdout. Only the caller chooses where to put it. Add `--html NEW_FILE` for the underlying counts and timings. Every view uses the same fixed reasons and report order.

The [offline report](TRACE.md#compare-the-records) uses the same parsed observations as the terminal. It keeps file paths, test names, XML and raw failure text out of the page. The header summarizes the patch. Each row compares the supplied report with the baseline, including the largest measured time change in milliseconds. Durations are compared in integer nanoseconds before formatting. Missing measurements leave a gap even if all observed tests passed. One known overrun still holds the change. Filtering affects only which rows are visible on screen.

A partial report can show a PASS title with no evidence below it. The writer closes the complete file in a private directory beside the destination, then creates a hard link at the requested name. An occupied name stays untouched. If the filesystem cannot create hard links, use the terminal result and a fresh destination on a compatible filesystem. An interrupted save keeps exit 1 for a known violation and returns 2 otherwise. A killed process may leave a private staging directory. This check covers visibility during a save, with no promise of recovery after power loss.

[Rehearse a missing report](LEARN.md#rehearse-a-missing-report) with all declared pairs present and at least two attempts. `--inject drop-first` omits the first pair. `--inject copy-latest` replaces the first pair with a copy of the last. Both keep the original attempt count and budgets. Compare with the ordinary review before making a decision. A fresh export of one job can still have different bytes. Only the CI owner can establish that two jobs ran.

[Compare two partial substitutions](TRACE.md#compare-the-records). With at least two attempts, `--inject spoof-retry` puts the last XML under the first binding. With one or more attempts, `--inject corrupt-junit` removes the last non-whitespace character of the final XML before hashing and parsing. Neither changes the files on disk. A malformed report alone leaves a gap. A contradiction with the retained digest is a known violation, even when parsing fails.

Use `--protect` with the full Git path, including any service directories. For example, protecting `services/review/src/ai_delivery/inputs.py` leaves the worker service’s copy out of scope. The checker cannot determine whether a caller supplied the organization’s complete protected list.
