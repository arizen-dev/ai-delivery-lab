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

Set `PROTECTED_FILE` to an exact repository-relative path, or omit the option. Repeat it to cover multiple files. Without `--baseline` the command only checks the observed run and protected paths. It cannot say which tests disappeared. Preserve the runner's exit status independently.

## Follow the evidence

1. [The command](src/ai_delivery/cli.py) opens local UTF-8 files of at most 16 MiB each. [The parser](src/ai_delivery/change.py) asks Git for NUL-delimited change statistics in a temporary directory. It never applies a patch. Renames also need a reverse lookup. A patch without standard prefixes could lose a directory in that lookup, so regenerate it.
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

Both jobs finish green. Four of five named cases remain. The comparison holds the second run. Restore the original selection, regenerate the current XML and rerun the comparison. With all five tests passing, the hold clears.

</details>
