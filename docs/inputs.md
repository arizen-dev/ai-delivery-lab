# Check your own delivery evidence

Both commands read local UTF-8 files of up to 16 MiB each. Use one repository and one comparable review window. Keep user records private. The CLI never submits a review or deploys anything.

## Review load

```sh
ai-delivery audit-prs prs.json --reviewer-ceiling 6
```

Supply an array of merged PRs like [this export](../examples/prs.json). Select `number`, `createdAt`, `mergedAt`, `labels` and `reviews`. Use the same time range and a stable reviewer alias throughout. Export all reviews and deduplicate by PR number before combining pages. The command rejects duplicate PR numbers. It cannot discover a page omitted by the exporter.

| Record | How it counts |
|---|---|
| One label named `ai-assisted` or `baseline` | Assigns the comparison group. Missing or conflicting labels stay unclassified. |
| `createdAt` and `mergedAt` | Elapsed hours from opening to merge. The median uses valid durations in each group and shows its sample size. |
| Review `author.login` | One PR per reviewer, even after multiple rounds. The busiest reviewer may equal the ceiling. One more PR triggers `HOLD`. |
| Review `state` | A recorded `CHANGES_REQUESTED` counts as rework once per PR, even after approval. Other supported states are `APPROVED`, `COMMENTED` and `DISMISSED`. |

Review load includes unclassified PRs. A missing review list is unknown. An empty list records zero reviews. Reviewers are compared case-insensitively. Missing author or state evidence excludes that PR from the rework denominator. An incomplete row or absent comparison group makes the result inconclusive unless a known ceiling violation already requires a hold.

The ceiling is your planned **PR count per reviewer over this export**. It does not measure effort, hours or simultaneous work. Compare like changes and similar team schedules before using the difference to plan staffing.

### Export from Git

For repositories that record review metadata in merge commits, run the following in a Unix shell from that repository. Use a new private destination for the export.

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

Repeat `Reviewed-by` for distinct reviewers. Use stable aliases without tabs. Use `yes` or `no` for both flags. The flag `Rework` records whether changes were requested. The command cannot infer review dates, reviewer identities or AI use from ordinary commit messages. Missing trailers leave gaps. If you squash merges or do not record trailers, use the PR export instead.

## Release evidence

```sh
ai-delivery check-release policy.json receipts.json
```

Start with a [policy](../examples/policy.json) and a [receipt array](../examples/receipts.json). A trusted exporter must bind approval and scan to the **same team, build and exact skill set**. Use immutable build and version references. Never combine independent approvals across teams or copy an earlier scan into a new receipt.

| Input | Meaning |
|---|---|
| `max_age_minutes` | Positive whole minutes for both the approval and scan. |
| `teams` | One rule per team with `build`, `skills` mapping skill IDs to versions, and a list of `approvers`. |
| Receipt | Exactly one record per team with `team`, `build`, `skills`, `approval` and `scan`. |
| `approval` | `by` must be a permitted reviewer, `approved` must be true and `at` must still be fresh. |
| `scan` | `passed` must be true and `at` must still be fresh. |

Use ISO timestamps with seconds, at most six fractional digits, and `Z` or a numeric offset such as `+02:00`. To reconstruct a historical decision, use `--at` with a timestamp. At a 60-minute limit, an approval at 09:00 expires exactly at 10:00 in the same zone.

A missing receipt or scan leaves that team `INCONCLUSIVE`. A failed scan, stale or future evidence, an unauthorized reviewer, a different build or a changed skill set gives `HOLD`. Extra teams and repeated receipts also hold the release. Read the individual team decisions before acting on the combined verdict.

A file is a snapshot. The checker cannot authenticate the records, verify the bytes behind a version, or observe later revocation. A deployment service must verify the live grant and the approved artifact at the write boundary. See [the release exercise](release.md) and [the operating checklist](../checklist.md).
