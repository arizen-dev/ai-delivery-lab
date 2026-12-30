# Check your own delivery evidence

Use `audit-prs` to see who carried the review load. Use `check-release` to see whether a specific build meets each team’s policy. Both read local UTF-8 files up to 16 MiB each. Keep exports private and use stable aliases.

## Review load

```sh
ai-delivery audit-prs prs.json --reviewer-ceiling 6
```

Export merged pull requests from one repository over the same period for both groups. Include `number`, `createdAt`, `mergedAt`, `labels` and `reviews` as in the [sample](../examples/prs.json). Collect every page and deduplicate by PR number. The command rejects duplicates but cannot detect a missing page.

| Record | How it counts |
|---|---|
| One label named `ai-assisted` or `baseline` | Assigns the comparison group. Missing or conflicting labels stay unclassified. |
| `createdAt` and `mergedAt` | Elapsed hours from opening to merge. The median uses valid durations in each group and shows its sample size. |
| Review `author.login` | One PR per reviewer, even after multiple rounds. The busiest reviewer may equal the ceiling. One more PR triggers `HOLD`. |
| Review `state` | A recorded `CHANGES_REQUESTED` counts as rework once per PR, even after approval. Other supported states are `APPROVED`, `COMMENTED` and `DISMISSED`. |

Unclassified PRs count toward load. Reviewer names match regardless of case. A missing author or state removes that PR from the rework denominator. An incomplete row or missing group gives an inconclusive result unless a reviewer already exceeds the ceiling.

**Whose work did you count?** The command counts distinct PRs per review login, including `COMMENTED` reviews by the author or a bot. With a ceiling of two, one author commenting on all three of their PRs triggers `HOLD`. So does one bot commenting on all three. If one independent reviewer handles two PRs and another handles the third, the load check passes. A comment alone does not establish approval.

For a staffing estimate, keep the raw result. In a separate copy, verify account identities against the team roster and compare each reviewer with the PR author. A login suffix cannot establish who acted. Retain reviews by confirmed people other than the author and rerun the same command over the same PRs and period. Flag unresolved identities and missing pages as unknown. Use an empty list only when the complete history confirms zero qualifying reviews.

### Export from Git

If merge commits carry review metadata, export their trailers to a new private file. Run this in the repository you want to measure.

```sh
git log --first-parent --merges --format='%H%x09%cI%x09%(trailers:only,unfold,separator=%x09)' > merges.tsv
ai-delivery audit-prs merges.tsv --format git --reviewer-ceiling 6
```

Add your reporting window to `git log`. Each line contains a merge ID, commit time and tab-separated trailers. Use the merge commit clock only where it represents the actual merge. These are the supported trailers on a merge commit.

```text
PR-Opened-At: 2026-03-10T07:30:00Z
AI-Assisted: no
Reviewed-by: review-a
Rework: yes
```

Use one `Reviewed-by` line per reviewer, with consistent aliases and no tabs. Both flags accept `yes` or `no`. `Rework` records whether anyone requested changes. Ordinary commit messages cannot establish reviewer identity, review dates or AI use. If you squash merges or omit trailers, use the PR export.

**Did anyone review the PR?** In a complete JSON export, `"reviews": []` records zero reviews. With both groups present and the load within the ceiling, that can pass (0). A missing `reviews` field or a Git record without `Reviewed-by` leaves the count unknown, even with `Rework: no`. The same check then returns `INCONCLUSIVE` (2). Get the review history before counting that PR as unreviewed.

## Release evidence

```sh
ai-delivery check-release policy.json receipts.json
```

Compare the [policy](../examples/policy.json) with [one receipt per team](../examples/receipts.json). Approval and scan must cover the **same team, build and exact skill versions**. A trusted exporter should use immutable references. A scan from an earlier build cannot clear its replacement.

| Input | Meaning |
|---|---|
| `max_age_minutes` | Positive whole minutes for both the approval and scan. |
| `teams` | One rule per team with `build`, `skills` mapping skill IDs to versions, and a list of `approvers`. |
| Receipt | Exactly one record per team with `team`, `build`, `skills`, `approval` and `scan`. |
| `approval` | `by` must be a permitted reviewer, `approved` must be true and `at` must still be fresh. |
| `scan` | `passed` must be true and `at` must still be fresh. |

Use ISO timestamps with seconds, at most six fractional digits, and `Z` or a numeric offset such as `+02:00`. To reconstruct a historical decision, use `--at` with a timestamp. At a 60-minute limit, an approval at 09:00 expires exactly at 10:00 in the same zone.

A missing receipt or scan leaves that team `INCONCLUSIVE`. A failed scan, stale or future evidence, an unauthorized reviewer, a different build or a changed skill set gives `HOLD`. Extra teams and repeated receipts also hold the release. Read the individual team decisions before acting on the combined verdict.

Check live permission at the point of deployment. A saved receipt cannot show a later withdrawal or prove who issued it. Verify the bytes behind the version as well. See the [release exercise](release.md) and [operating checklist](../checklist.md).
