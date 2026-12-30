# When an ordinary CI check is enough

## When NOT to use this

Use your test runner's result for a single known suite if CI already enforces required tests, skips and protected paths on the exact build. A diff plus two reports helps when a selection change leaves CI green. Keep approval, security scanning and deployment receipts in the [release check](README.md#use-your-own-records).

If CI already retains every attempt and checks the same budgets, use its native view. The [local review](LEARN.md#level-4-review-an-automated-change) is useful when a reviewer sees only the latest green run. It relies on an independent attempt count. One run cannot establish a typical duration. Recheck a timing regression on comparable workers before changing the limit.

## Where this check stops

- A renamed test appears as one loss and one addition. Review the change before approving a new baseline. A passing test that kept its name may now check less.
- Ambiguous counts stop the comparison. One pytest 9.2.0 run here declared 129 tests, including 72 successful subtests, but exported only 57 named cases. The report could not identify all 129. Use an exporter with individually named observations or select a suite with consistent counts. Do not silently lower the expected total.
- Use root-relative diffs with the normal prefixes. A partial diff, alternate path mapping or omitted file can conceal a protected change. Compare against the actual repository when it is available. The tool reads exported evidence without validating its origin.

## Measure report processing

[The producer](benchmarks/cases.py) runs 10,000 timestamp round trips against the same parser across UTC offsets. Use Python 3.12 with pytest, Git and a new private output directory on Linux. From the project root, choose the revision immediately before the input adapter as `BASE`.

```sh
export PYTHONPATH="$PWD/src"
git diff --no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/ \
  "$BASE" HEAD -- src > "$OUT/change.diff"
python3 -B -m pytest -q benchmarks/cases.py --junitxml="$OUT/cases.xml"
python3 -B benchmarks/measure.py plain "$OUT/change.diff" "$OUT/cases.xml"
python3 -B benchmarks/measure.py check "$OUT/change.diff" "$OUT/cases.xml"
```

[Both arms](benchmarks/measure.py) ask Git for statistics and read the same JUnit file twice as an unchanged control. The plain arm matches passing identities in known pytest output. The checked arm also inspects suite totals, identities and outcomes. Compare the printed counts before comparing time.

| One Linux run, Python 3.12.13 | Named cases retained | Seconds | Python peak RSS (KiB) |
| --- | ---: | ---: | ---: |
| Plain | 10,000 / 10,000 | 0.0717 | 27,944 |
| Checked | 10,000 / 10,000 | 0.1419 | 30,448 |

The patch touched four source files. Both commands exited 0 with no errors. Timing includes patch and report reads, Git and comparison. It excludes process startup and generating the report. RSS covers the Python process, excluding the Git child. One report and repeated timestamp checks measure processing cost on this host. They say little about the distribution of changes, real CI duration or defect detection. [Try the missing-test control](ARCHITECTURE.md#try-a-smaller-green-run).

## Measure one review at a time

Can an unreadable billing record make a change look cheap? The [fault benchmark](benchmarks/scale.py) passes one synthetic metrics record at a time to the installed `review-pr` handler. It reuses one small patch, build, JUnit pair and binding. Each record goes through the actual Git, XML, digest, budget and comment checks.

From a trusted checkout or unpacked source distribution, run in a fresh Linux process using the installed package and Git.

```bash
python3 -IB -m unittest discover -s benchmarks -p 'test_scale.py'
python3 -IB benchmarks/scale.py --traces 5000 --max-p95-ms 50 --max-rss-kib 131072
```

The same ten patterns repeat with distinct costs. An exact tie and the clean record after a broken line pass. A cent over, a nanosecond over, a mismatched build and a cost breach with missing latency hold. Truncation, a duplicate JSON key, invalid UTF-8 and missing latency alone are inconclusive. At 5,000 lines expect 1,000 passes, 2,000 holds and 2,000 inconclusive results. Each reason and exit is checked in order. The input and decision hashes exclude timing. The CLI still takes one metrics object per review. JSONL is the benchmark's input stream.

The nearest-rank p95 covers staging a line, executing the handler and reading its output. It excludes trace generation, interpreter startup and hosted orchestration. The memory check adds Python's peak RSS to the largest serial child peak, a conservative upper bound for these processes. It includes setup. The benchmark exits 1 on a wrong decision, missing line or breached bound. Invalid settings exit 2. Choose limits before the run. A local pass gives no throughput guarantee for larger artifacts or parallel workers.
