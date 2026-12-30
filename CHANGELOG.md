# Changes

The default review still produces Markdown. [Migration from v0.5](#migration-from-v05) covers the optional reports and failure checks.

## Unreleased · v0.7 candidate

- [Three GitHub Actions templates](examples/workflows/README.md) keep earlier failures visible. They stay inactive under `examples/`. Posting a comment requires explicit opt-in.
- [Measure review time and memory](TRADEOFFS.md#measure-one-review-at-a-time) on 1,000–5,000 synthetic records. The benchmark checks each decision and reason.

- `review-pr --format pr-comment` produces JSON with a Markdown body. `--format sarif` writes a SARIF 2.1.0 log. Both distinguish missing evidence from violations and preserve the exit status.
- `--metrics` adds [whole-run cost and time limits](TRACE.md#save-a-ci-decision). The capture script writes two new JSON files with locally measured intervals. Existing per-test checks still apply.

## Unreleased · v0.6 candidate

`ai-delivery review-pr` now shows each attempt beside the overall decision. The [walkthrough](LEARN.md#summarize-the-attempts-in-github-actions) pairs a real Git patch with a built archive and pytest reports.

### Migration from v0.5

Keep existing inputs and commands. The review exits 0 for a pass, 1 for a known violation and 2 for insufficient evidence. A missing duration cannot cancel a measured overrun on another required test.

- Add `--format github` for a compact job summary. In a trusted GitHub Actions step, append stdout to `"$GITHUB_STEP_SUMMARY"` and preserve the command's exit status. The CLI makes no network requests.
- Add `--html NEW_FILE` for a standalone local review. Inspect patch totals, filter reports with findings and expand a row to distinguish missing, failed or skipped tests. [Compare the same passing suite under two path policies](TRACE.md#review-a-real-test-only-fix).
- Use a fresh private destination. If writing fails, a known violation still exits 1. Otherwise a failed write exits 2. Check the command output before opening any existing file.
- To [rehearse a missing report](LEARN.md#rehearse-a-missing-report), supply every report and binding for at least two attempts. `--inject drop-first` removes the first pair in memory. `--inject copy-latest` substitutes the last pair for the first. Both retain the declared count. Remove the flag to review the original evidence.
- [Try the monorepo trace](TRACE.md) with `benchmarks/review.py --monorepo`. Pass full repository-relative paths to `--protect`. The default producer keeps the original layout.
- Use `--inject corrupt-junit` for a truncated last report or `--inject spoof-retry` to replace only the first XML. A mismatch with a retained binding holds the review. Copying an entire pair instead leaves a duplicate and a gap.
- [Test the installed package](CONTRIBUTING.md#check-installed-artifacts) before promotion. Source tests can pass even when the packaged tests fail to import the CLI.

Keep the original CI records. Only the run history can establish how many jobs ran and which exports belong to them.
