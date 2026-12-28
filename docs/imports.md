# Follow an import fix from complaint to recovery

[Engineering map](map.md) · [Review workflow](development.md) · [Release controls](release.md)

**Complaint.** “The importer rejects a file with 100 rows.” A developer suggests increasing the maximum to 101. Before looking at code, write down two files that could disprove this fix. Would a test that accepts exactly 100 settle the issue?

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

A global allowance of 101 admits the second file. Always subtracting one does too. Counting physical lines also breaks on a quoted newline. The [independent expectations](../test_intake.py) cover all three inputs, a second oversized file, embedded newline and missing format authority. This small parser accepts nonempty item names and ASCII digit quantities. It does not implement a general import service, resource limits or full business validation.

## Distinguish two kinds of stale context

| Observation | Evidence to retrieve | Action |
| --- | --- | --- |
| The approved limit is current. The assistant used old API notes saying the parser returned a count including the header. | At the pinned revision inspect the adapter signature and capture the count it actually passes for both 101-line files. | Refresh the API example and remove any second subtraction. Keep the product rule and boundary tests fixed. |
| Parser output agrees with the current API. The assistant used an old requirement saying “under 100”. | Compare the effective rule and its approval history outside the patch. | Update the expectation only after the owner confirms the active version. A missing version requires review. |

**Try the distinction.** If the adapter passes 100 and the validator rejects it, which component can a second subtraction conceal? A strict less-than check would accept 99 after that subtraction and wrongly accept 101 reduced to 100 if someone later corrected the comparator. Keep the adapter test and the independent limit test.

## Carry the decision to release

1. **Reviewer.** Record the rule version, adapter version, permitted files, failing case, unaffected control and tested revision. Prefer a deterministic fix. Compare any assistant proposal on the same fixtures, review minutes and rework. Reject a proposal that bypasses a required check.
2. **Build owner.** Bind the reviewed revision to the built artifact and configuration. Run the file fixtures against that artifact. Recheck current policy, scan and authorization at release. Run `python3 -ESB journey.py --summary` for a **separate simulation** of approval, deployment and team-specific rollback. Its receipts do not certify the importer.
3. **Operator.** First compare both versions on approved synthetic or shadow records without writing them twice. Limit initial writes to one reversible group. Split outcomes by declared header mode and client version. Pause on an oversized acceptance, a disputed side effect or a rejection of the 100-record control.
4. **Incident lead.** Contain the affected route. Check schema compatibility before restoring the last known safe artifact. If that path still rejects legal files, hold them for manual review. Match each prior import to a durable receipt and reconcile uncertain writes before resubmission. Verify accepted records, rejected records, duplicates and the unaffected client. A version change cannot retract an already accepted import.

The last two steps are a design exercise. The scripts use local fixtures and never write customer records. [Compare with a runtime feature](runtime.md) that drafts explanations while the validator retains authority.
