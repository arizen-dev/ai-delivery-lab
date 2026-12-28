# Follow an import fix from complaint to recovery

[Engineering map](map.md) · [Review workflow](development.md) · [Release controls](release.md)

**Choose your starting point.** A file can pass validation without giving the operator proof that the receiver imported it. Start with the complaint if you’re reviewing the code. If the tests already pass, [inspect the execution records](#did-both-imports-finish).

Keep one [decision record](../FIELD_GUIDE.md#team-decision-record) as you go. Run the commands from the repository root with CPython 3.12 and only the trusted examples.

**Complaint.** “The importer rejects a file with 100 rows.” A developer suggests increasing the maximum to 101. Before looking at the code, describe two files that could expose a mistake in the proposed fix. Would a test that accepts exactly 100 settle the issue?

## Establish the contract

Give the product owner two examples, including a file with 100 data records and a header. Does the header count? Is the upper bound inclusive? If the rule is missing or contradictory, keep the current restriction and request a decision. A test from an older release cannot answer for the owner.

Assume the owner approves **up to 100 data records**, with an optional header declared by the caller. The file adapter parses the agreed two-column dialect, validates any declared header and gives a count to the limit check. A model may suggest a patch. It has no role deciding the count, raising the limit or approving its own test.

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

Both 101-line files look the same to a line counter. The file with a header contains 100 data records and fits the limit. The other contains 101. Raising the limit to 101 or always subtracting one would admit the oversized file. A quoted newline can also spread a single record across physical lines.

The [independent expectations](../test_intake.py) cover all three inputs, a second oversized file, embedded newline and missing format authority. This small parser accepts nonempty item names and ASCII digit quantities. It does not implement a general import service, resource limits or full business validation.

## Distinguish two kinds of stale context

| Observation | Evidence to retrieve | Action |
| --- | --- | --- |
| The approved limit is current. The assistant used old API notes saying the parser returned a count including the header. | At the pinned revision inspect the adapter signature and capture the count it actually passes for both 101-line files. | Refresh the API example and remove any second subtraction. Keep the product rule and boundary tests fixed. |
| Parser output agrees with the current API. The assistant used an old requirement saying “under 100”. | Compare the effective rule and its approval history outside the patch. | Update the expectation only after the owner confirms the active version. A missing version requires review. |

**Try the distinction.** The adapter passes 100 and the validator rejects it. Why would subtracting one more seem to fix the problem?

The strict comparison now sees 99 and accepts the file. The extra subtraction hides the faulty comparison. Once someone corrects the comparison to include 100, a file with 101 records will slip through as 100. Keep separate tests for the count the adapter supplies and the limit the validator enforces.

## Did both imports finish?

**Worked example.** The validator returns `ACCEPT` when a file qualifies for import. To confirm completion, the owner requires exactly one receiver record matching the team, local batch number, file digest and parsed data count. The digest identifies the file contents. Two customers can send identical bytes, so the operator also needs to check which team submitted the batch.

For example, North submits batch 6 with 99 data records. If the expected digest is D and the receiver records exactly one `(North, 6, D, 99)`, the operator can confirm that batch. An invoice alone cannot tell the operator which file arrived.

**Your turn.** North and South each submit their own batch 7. Both use the same file with a declared header and 100 data records. The old process completed both for 200 cents total. The new bill is 160 cents. Both teams have approval, no reported incident and no additional review or rework charges. Only North’s captured evidence changes across A, B and C. South is your control.

```sh
python3 -ESB import_receipts.py --show
```

Read each tuple as `(team, batch, SHA-256, data count)`. `None` means the observation is unavailable. Before checking, write a row for each case in the [team decision record](../FIELD_GUIDE.md#team-decision-record). Which batches can you confirm? What is missing or contradictory? Can you justify 80 cents per completed batch? Name the next person to act, the evidence that would reverse your call and what must stay unchanged. Decide whether to send another file.

```sh
python3 -ESB import_receipts.py
python3 -ESB -m unittest -v test_import_receipts
```

<details>
<summary>Check the decisions and the recovery</summary>

[The comparison](../import_receipts.py) first gives [the pilot rule](../rollout.py) two successful validations as its acceptance count. It returns `CONTINUE` because 160 / 2 beats 200 / 2. The calculation assumes both imports finished. Check the receiver records before using that figure.

| Case | North | South | Evidence and next action |
| --- | --- | --- | --- |
| A | CONFIRMED | CONFIRMED | Each record belongs to its own team. Both completions support the 80-cent calculation. |
| B | REVIEW | CONFIRMED | The operator looks up North’s original batch 7 at the receiver. Preserve the unresolved state if the lookup is unavailable. |
| C | HOLD | CONFIRMED | North’s evidence names South. Preserve the conflicting capture and ask the integration owner to trace the team lookup. Require corrected evidence for North and verify South again. |

Only A supports 80 cents per completed batch from the initial capture. In B, two lookups of North’s original batch each return `CONFIRMED`. The receiver still has two rows, and the original records now support the same unit cost.

C remains disputed because both captures name South. Counting South twice would hide the gap in North’s evidence. Missing evidence alone cannot establish that a write failed. None of the three cases calls for another submission.

**Independent check.** Cover the bill. For each expected team, compare all four fields and count matching rows. Then uncover the bill and count completed batches only when the evidence is settled. [The tests](../test_import_receipts.py) also reject a duplicate receipt, a different file and a different count.

</details>

This fixture calls the [actual parser and limit check](../intake.py) and appends accepted records in memory. The three captures describe one pair of executions per run. Each command recreates the fixture. The simulation has no durable receiver, authenticated bill or automatic retry protection. The green patch exercise uses separate snippets. No patch is installed here.

## Carry the decision to release

1. **Reviewer.** Record the rule version, adapter version, permitted files, failing case, unaffected control and tested revision. Prefer a deterministic fix. Compare any assistant proposal on the same fixtures, review minutes and rework. Reject a proposal that bypasses a required check.
2. **Build owner.** Bind the reviewed revision to the built artifact and configuration. Run the file fixtures against that artifact. Recheck current policy, scan and authorization at release. Run `python3 -ESB journey.py --summary` for a **separate simulation** of approval, deployment and team-specific rollback. Its receipts do not certify the importer.
3. **Operator.** First compare both versions on approved synthetic or shadow records without writing them twice. Limit initial writes to one reversible group. Split outcomes by declared header mode and client version. Pause on an oversized acceptance, a disputed side effect or a rejection of the 100-record control.
4. **Incident lead.** Contain the affected route. Check schema compatibility before restoring the last known safe artifact. If that path still rejects legal files, hold them for manual review. Match each prior import to a durable receipt and reconcile uncertain writes before resubmission. Verify accepted records, rejected records, duplicates and the unaffected client. A version change cannot retract an already accepted import.

Production rollout and incident response are design exercises. The local receipt check never writes customer records. [Compare with a runtime feature](runtime.md) that drafts explanations while the validator retains authority.
