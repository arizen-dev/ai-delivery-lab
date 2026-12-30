# Changes

## Unreleased · v0.7 candidate

- [Three reusable Actions workflows](examples/workflows/README.md) check the same evidence, including earlier failures. They stay inactive under `examples/`. Posting a comment requires explicit opt-in.
- [Measure the review handler](TRADEOFFS.md#measure-one-review-at-a-time) with 1,000–5,000 synthetic records. Check exact decisions and reasons before interpreting time or memory.

- `review-pr --format pr-comment` writes JSON with a Markdown body. `--format sarif` writes a SARIF 2.1.0 log. Both preserve the exit decision and distinguish gaps from violations. Keep the existing default for detailed Markdown.
- Opt in to [whole-run limits](TRACE.md#save-a-ci-decision) with `--metrics`. Without that file or the two new limits, the existing per-test timing rule is unchanged. The capture script supplies two additional JSON files with locally measured intervals.

## Unreleased · v0.6 candidate

A green retry can hide a failure. `ai-delivery review-pr` can now show each report alongside the decision for the whole change. The [local walkthrough](LEARN.md#summarize-the-attempts-in-github-actions) uses a Git patch, a built archive and JUnit reports from pytest.

### Migration from v0.5

Keep your existing inputs and commands for detailed Markdown. The review still exits 0 when the supplied checks pass, 1 for a known violation and 2 when the evidence cannot settle the decision. A missing duration cannot clear a known overrun on another required test.

- Add `--format github` for a compact job summary. In a trusted GitHub Actions step, append stdout to `"$GITHUB_STEP_SUMMARY"` and preserve the command's exit status. The CLI makes no network requests.
- Add `--html NEW_FILE` for a standalone local review. Inspect patch totals, filter reports with findings and expand a row to distinguish missing, failed or skipped tests. [Compare the same passing suite under two path policies](TRACE.md#review-a-real-test-only-fix).
- Use a fresh private destination. If writing fails, a known violation still exits 1. Otherwise a failed write exits 2. Check the command output before opening any existing file.
- To [rehearse a missing report](LEARN.md#rehearse-a-missing-report), supply every report and binding for at least two attempts. `--inject drop-first` removes the first pair in memory. `--inject copy-latest` substitutes the last pair for the first. Both retain the declared count. Remove the flag to review the original evidence.
- [Try the monorepo trace](TRACE.md) with `benchmarks/review.py --monorepo`. Pass full repository-relative paths to `--protect`. The default producer keeps the original layout.
- Use `--inject corrupt-junit` for a truncated last report or `--inject spoof-retry` to replace only the first XML. A mismatch with a retained binding holds the review. Copying an entire pair instead leaves a duplicate and a gap.
- Before promotion run the [installed checks](CONTRIBUTING.md#check-installed-artifacts) once. A source-only pass gives no evidence that the packaged tests can import the CLI.

Keep the original CI records. The summary cannot establish that two different exports came from different jobs or that CI supplied every attempt.
