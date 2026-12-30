# Follow an import fix from complaint to recovery

[Engineering map](map.md) · [Review workflow](development.md) · [Release controls](release.md)

“The importer rejects my file with 100 rows.” A developer suggests raising the limit to 101. That would fix this complaint and could let another customer submit too many records.

[Check the counting rule](#establish-the-contract) if you’re reviewing the fix. If validation already passes, [check the receiver](#did-both-imports-finish). The two checks answer different questions.

Run the trusted examples from the repository root with CPython 3.12. [Decision record](../FIELD_GUIDE.md#team-decision-record)

## Establish the contract

Does the header count? Is 100 allowed? Give the product owner two examples, one with a header and one without. If the approved versions disagree, keep the current restriction until the owner settles the rule.

For this case the owner approves **up to 100 data records**. The caller declares whether the file has a header. The adapter parses the agreed two-column format, validates any declared header and passes the data count to the limit check. An assistant can propose a patch. The owner decides the rule and the reviewer checks it independently.

## Run the competing explanations

```sh
python3 -ESB replay.py
python3 -ESB intake.py
python3 -ESB -m unittest -v test_intake test_decisions
```

[The original exercise](../replay.py) isolates the comparison at 99, 100 and 101. Both proposed repairs satisfy their own tests. The inclusive specification selects the code fix. [The file exercise](../intake.py) tests the separate counting boundary with a [CSV reader](https://docs.python.org/3/library/csv.html).

| Raw fixture | Physical lines | Parsed records | Required outcome |
| --- | ---: | ---: | --- |
| Header, then 100 items | 101 | 100 | Accept |
| 101 items without a header | 101 | 101 | Reject |
| 100 items without a header | 100 | 100 | Accept |

A line counter sees 101 lines in both of the first two files. Raising the limit or always subtracting one admits the oversized file. A quoted newline can also split one record across two lines.

The [independent tests](../test_intake.py) cover all three inputs, another oversized file, an embedded newline and a missing header convention. The example accepts nonempty item names and ASCII digit quantities. A real service needs separate resource limits and business validation.

## Distinguish two kinds of stale context

| Observation | Evidence to retrieve | Action |
| --- | --- | --- |
| The approved limit is current. The assistant used old API notes saying the parser returned a count including the header. | At the pinned revision inspect the adapter signature and capture the count it actually passes for both 101-line files. | Refresh the API example and remove any second subtraction. Keep the product rule and boundary tests fixed. |
| Parser output agrees with the current API. The assistant used an old requirement saying “under 100”. | Compare the effective rule and its approval history outside the patch. | Update the expectation only after the owner confirms the active version. A missing version requires review. |

The adapter passes 100 and the validator rejects it. Why would subtracting one more seem to fix the problem?

The strict comparison now sees 99 and accepts the file. The extra subtraction hides the faulty comparison. Once someone corrects the comparison to include 100, a file with 101 records will slip through as 100. Keep separate tests for the count the adapter supplies and the limit the validator enforces.

## Did both imports finish?

Match four fields at the receiver. Use the submitting team, its local batch number, the file digest and the parsed data count. Two customers can send identical bytes.

If North sends batch 6 with digest D and 99 records, exactly one receiver row matching `(North, 6, D, 99)` confirms it. An invoice alone cannot.

Now North and South both send batch 7. Each submits the same file with a header and 100 data records. The old process completed both for 200 cents. The new bill is 160 cents. Both teams have approval, no reported incident and no extra review or rework charges. Only North’s evidence changes across A, B and C.

```sh
python3 -ESB import_receipts.py --show
```

Each row shows `(team, batch, SHA-256, data count)`. `None` means the observation is unavailable. Can you justify 80 cents per completed batch in all three cases? Would you send another file?

```sh
python3 -ESB import_receipts.py
python3 -ESB -m unittest -v test_import_receipts
```

<details>
<summary>Check the decisions and the recovery</summary>

[The comparison](../import_receipts.py) counts two successful validations. The [pilot rule](../rollout.py) returns `CONTINUE` because 160 / 2 beats 200 / 2. That arithmetic assumes both imports finished. Here’s what the receiver actually supports.

| Case | North | South | Evidence and next action |
| --- | --- | --- | --- |
| A | CONFIRMED | CONFIRMED | Each record belongs to its own team. Both completions support the 80-cent calculation. |
| B | REVIEW | CONFIRMED | The operator looks up North’s original batch 7 at the receiver. Preserve the unresolved state if the lookup is unavailable. |
| C | HOLD | CONFIRMED | North’s evidence names South. Preserve the conflicting capture and ask the integration owner to trace the team lookup. Require corrected evidence for North and verify South again. |

Only A supports 80 cents per completed batch from the initial capture. In B, two lookups of North’s original batch each return `CONFIRMED`. The receiver still has two rows, and the original records now support the same unit cost.

C remains disputed because both captures name South. Counting South twice would hide the gap in North’s evidence. Missing evidence alone cannot establish that a write failed. None of the three cases calls for another submission.

Match all four fields for each team before dividing the bill by completed batches. [The tests](../test_import_receipts.py) also reject a duplicate receipt, a different file and a different count.

</details>

The fixture uses the [actual parser and limit check](../intake.py). Each command starts fresh and stores the accepted rows in memory. All three captures describe the same pair of executions. The exercise installs no patch and provides no durable receiver, authenticated bill or automatic retry protection.

## Carry the decision to release

1. **Reviewer.** Save the rule, adapter version, permitted inputs, failing example, unaffected control and tested revision. Compare a direct fix with any assistant proposal on the same fixtures, review time and rework. Reject a bypassed check.
2. **Build owner.** Bind the reviewed revision to the build and configuration. Run the file fixtures on that build. Recheck policy, scan and approval at release. The separate `python3 -ESB journey.py --summary` example models team rollback. Its receipts cover the review instructions, not this importer.
3. **Operator.** Compare both versions on approved shadow or synthetic input without double writes. Start with one reversible group. Split outcomes by header mode and client version. Pause on an oversized acceptance, a disputed write or rejection of the 100-record control.
4. **Incident lead.** Pause the affected route. Check schema compatibility before restoring the previous build. Send legal files that still fail to manual review. Reconcile uncertain writes against durable receipts before resubmitting. Verify accepted and rejected records, duplicates and the unaffected client. A rollback cannot retract an accepted import.

Production rollout and incident response are design exercises. The local receipt check never writes customer records. [Compare with a runtime feature](runtime.md) that drafts explanations while the validator retains authority.
