# Rollout simulations

Two teams want the same update to their code review instructions. The release owner decides who can install version 2. Later, the director decides who should keep it.

## Run a two-team rollout

Both teams submit the same build. The second run removes one bill from Coral’s cost record. Finance holds that bill. What changes for each team?

[Case files](../../FIELD_GUIDE.md#make-the-calls) · [Review checklist](../../checklist.md)

Run both commands from the source root with CPython 3.12. They work offline without installation.

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
```

<details>
<summary>Check both rollout decisions</summary>

Look for `frozen ALLOW | current HOLD | renewed with scan ALLOW`. Both teams need fresh approval and a scan. Blue’s accepted changes fall from 90 to 88 per 100, so Blue rolls back. Coral reaches 92 at a lower cost per acceptance and qualifies for another limited trial.

Without the bill, Coral stays on v2 while Finance resolves the cost (`REVIEW`). [Compare a bill of $272 with $272.01](../../FIELD_GUIDE.md#try-a-changed-condition). Coral accepts 92 changes in both runs.

</details>

Each command starts with a fresh history in memory. When [checking recovery](../../FIELD_GUIDE.md#from-approval-to-recovery), use receipts from the same run.

[Try a third team](../../docs/adoption.md#check-a-third-team) with the [Cedar record](cedar.json), or [return to your own data](../../README.md#use-your-own-records).
