# Changes

## Unreleased · v0.6 candidate

A green retry can hide a failure. `ai-delivery review-pr` can now show each report alongside the decision for the whole change. The [local walkthrough](LEARN.md#summarize-the-attempts-in-github-actions) uses a Git patch, a built archive and JUnit reports from pytest.

### Migration from v0.5

Keep your existing inputs and commands for detailed Markdown. The review still exits 0 when the supplied checks pass, 1 for a known violation and 2 when the evidence cannot settle the decision. A missing duration cannot clear a known overrun on another required test.

- Add `--format github` for a compact job summary. In a trusted GitHub Actions step, append stdout to `"$GITHUB_STEP_SUMMARY"` and preserve the command's exit status. The CLI makes no network requests.
- Add `--html NEW_FILE` for a standalone local review. Use a fresh private destination. If writing fails, a known violation still exits 1. Otherwise a failed write exits 2. Check the command output before opening any existing file.
- To [rehearse a missing report](LEARN.md#rehearse-a-missing-report), supply every report and binding for at least two attempts. `--inject drop-first` removes the first pair in memory. `--inject copy-latest` substitutes the last pair for the first. Both retain the declared count. Remove the flag to review the original evidence.

Keep the original CI records. The summary cannot establish that two different exports came from different jobs or that CI supplied every attempt.
