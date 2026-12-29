# Rollout simulations

Run these commands from the repository root. Start with the [review checklist](../../checklist.md).

## Run a two-team rollout

Blue and Coral are considering the same update to their code review instructions. A release owner decides whether each team can install version 2 (v2). A director then decides whether to continue the trial.

Read [cases 2 and 3](../../FIELD_GUIDE.md#make-the-calls) before running the commands. Which teams can install v2, and which should keep it? If Coral’s review bill goes missing, what stays installed and who can unblock the next trial?

Use CPython 3.12 from the source root. No installation, model, credentials or network needed.

```sh
python3 -ESB journey.py --summary
python3 -ESB journey.py --summary --missing-review
```

<details>
<summary>Check both rollout decisions</summary>

Look for `frozen ALLOW | current HOLD | renewed with scan ALLOW`. Each team needs a fresh approval and a security scan. Compared with 90 accepted changes out of 100, Blue drops to 88 and rolls back. Coral reaches 92 at lower cost per acceptance. Its director can authorize another limited trial.

The second run removes Coral’s review bill. Coral stays on v2, but expansion waits for Finance (`REVIEW`). [Try a bill of $272, then $272.01](../../FIELD_GUIDE.md#try-a-changed-condition). With 92 acceptances both times, can one cent reverse the decision?

</details>

Each run starts with a fresh history in memory. When you [trace approval, rollout and recovery](../../FIELD_GUIDE.md#from-approval-to-recovery), keep the receipts from each run together.

[Try a third team](../../docs/adoption.md#check-a-third-team) with the [Cedar record](cedar.json), or [return to your own data](../../README.md#use-your-own-records).
