# When an ordinary CI check is enough

## When NOT to use this

If CI already checks the exact build, required tests, skips and protected paths, keep using it. The useful extra comparison here is a green run against a previous green run that covered more tests. [Release approval and scan freshness](README.md#use-your-own-records) are separate decisions.

If the reviewer sees only the latest result, the [local review](LEARN.md#level-4-review-an-automated-change) can put the first failure beside the retry. You need an independent count of attempts. If the native job view already keeps every attempt and checks the same budgets, use that view.

## Where this check stops

- A rename looks like a loss and an addition. Check the actual assertion before approving a new baseline. A test can also keep its name and check less.
- In one pytest 9.2.0 run, the suite counted 129 tests, including 72 successful subtests, but exported only 57 named cases. The checker stopped. Choose an exporter that names each observation or a suite with consistent counts. Lowering the expected count would hide the gap.
- A partial diff, missing prefix or alternate path mapping can hide a protected edit. Export the entire change from the root with the usual prefixes and compare it with the repository when available. The tool trusts the export.

## Measure report processing

How much time does the extra review take? The [producer](benchmarks/cases.py) runs 10,000 timestamp round trips across UTC offsets. Use Linux, Git and Python 3.12 with pytest. Set `OUT` to a new private directory and `BASE` to the revision immediately before the input adapter. Run from the repository root.

```sh
export PYTHONPATH="$PWD/src"
git diff --no-ext-diff --no-textconv --no-color --src-prefix=a/ --dst-prefix=b/ \
  "$BASE" HEAD -- src > "$OUT/change.diff"
python3 -B -m pytest -q benchmarks/cases.py --junitxml="$OUT/cases.xml"
python3 -B benchmarks/measure.py plain "$OUT/change.diff" "$OUT/cases.xml"
python3 -B benchmarks/measure.py check "$OUT/change.diff" "$OUT/cases.xml"
```

[Both approaches](benchmarks/measure.py) ask Git for statistics and read the same JUnit file twice. The plain check compares passing test identities in known pytest output. The lab also checks suite totals, identities and outcomes.

| One Linux run, Python 3.12.13 | Named cases retained | Seconds | Python peak RSS (KiB) |
| --- | ---: | ---: | ---: |
| Plain | 10,000 / 10,000 | 0.0717 | 27,944 |
| Checked | 10,000 / 10,000 | 0.1419 | 30,448 |

Both checks retained the same 10,000 cases and exited 0 on a four-file patch. The plain check was faster here. The clock includes reading the patch and reports, Git and comparison. It excludes process startup and generating the report. Peak resident memory covers Python alone.

One repeated workload cannot estimate defect detection or CI time on other machines. [Remove a required test](ARCHITECTURE.md#try-a-smaller-green-run) to see whether the extra check affects your decision.

## Measure one review at a time

Can an unreadable billing record make a change look cheap? The [fault benchmark](benchmarks/scale.py) passes one synthetic metrics record at a time to the installed `review-pr` handler. It reuses one small patch, build, JUnit pair and binding. Each record goes through the actual Git, XML, digest, budget and comment checks.

From a trusted checkout or unpacked source distribution, run in a fresh Linux process using the installed package and Git.

```bash
python3 -IB -m unittest discover -s benchmarks -p 'test_scale.py'
python3 -IB benchmarks/scale.py --traces 5000 --max-p95-ms 50 --max-rss-kib 131072
```

The stream repeats ten patterns with different costs. The table shows the expected split over 5,000 lines.

| Verdict | Records | Examples |
|---|---:|---|
| PASS | 1,000 | Exact tie, clean record after a broken line |
| HOLD | 2,000 | One cent or one nanosecond over, wrong build, cost overrun with missing latency |
| INCONCLUSIVE | 2,000 | Truncated input, duplicate JSON key, invalid UTF-8, missing latency alone |

The benchmark checks every exit and reason in order. Timing stays out of the input and decision hashes. Only the benchmark reads JSONL. The CLI takes one metrics object per review.

The nearest-rank 95th percentile includes staging one line, executing the handler and reading its output. It excludes trace generation, interpreter startup and hosted orchestration. The memory bound adds Python’s peak resident memory to the largest serial child peak, including setup.

Choose limits before measuring. A wrong decision, missing line or breached bound exits 1. Invalid settings exit 2. Recheck regressions on comparable workers. This local run cannot predict throughput with larger artifacts or parallel workers.
