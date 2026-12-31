# Where does AI make sense in software delivery?

A team has a failing import test. An assistant can make it green by changing one character in the validator. It can also make it green by changing the test. Which edit would you pay for?

Start with work that takes judgment to draft and is cheap to check. A reviewer can often verify a proposed boundary case faster than they can trace every caller. If the change is already an exact replacement, try a script first. If two owners disagree about the rule, settle it before asking anyone to code.

## Compare three fixes for one ticket

The owner says **up to 100 data rows**. The importer currently accepts fewer than 100. The reviewer keeps the expected results for 99, 100 and 101 outside the proposed edit.

The [comparison](../delivery_fit.py) runs a hand-written fix, a deterministic replacement for this exact validator and a saved proposal standing in for an AI-assisted edit. Each gets the [same independent check](../replay.py). In the first run, all three produce identical validator code. Only the assumed costs differ. The assisted route has the lowest drafting cost. Does it beat the cheaper of the other two after review and rework?

From the checkout or extracted source archive, use Python 3.12. The script runs only the bundled examples in temporary directories. The checks are real. The prices and proposed edits are illustrative. No model runs.

```sh
python3 -ESB delivery_fit.py
```

<details>
<summary>Compare the cost of one accepted change</summary>

| Route | Direct work and tools | Review | Rework | Total |
| --- | ---: | ---: | ---: | ---: |
| Manual | $9 | $3 | $0 | $12 |
| Exact replacement | $5 | $3 | $0 | $8 |
| Assisted | $2 | $4 | $1 | $7 |

All three edits accept 99 and 100 and reject 101. The assisted route saves **$1** against the best accepted alternative. Comparing only the drafting bills would suggest a $3 saving against that same script.

Here `CONTINUE` means the assisted route earned another trial under the [pilot rule](../rollout.py). The $7 already includes review. Keep the script for routine work until the advantage holds on fresh tickets with real bills. One patch cannot establish a team-wide saving or clear a release.

</details>

## Change the bill, then change the patch

The command takes integer cents. Hold the manual and scripted edits fixed. What happens when rework costs exactly $2? What if the bill never arrives?

```sh
python3 -ESB delivery_fit.py --rework-cents 200
python3 -ESB delivery_fit.py --rework-cents 201
python3 -ESB delivery_fit.py --missing-rework
python3 -ESB delivery_fit.py --test-edit --missing-rework
```

At **$2**, the assisted total ties the script at $8. The comparison returns `REVIEW`. Keep the script unless a separate benefit justifies the extra step. At **$2.01** the assisted route costs more and returns `STOP`. With an unknown bill, `REVIEW` leaves the cost question open.

The last run keeps that bill missing and substitutes a test edit. Its own test passes, but the importer still rejects 100. The reviewer sees `MISMATCH` and zero accepted changes. That is enough to `STOP` even without a price. Never divide the bill by a green test count.

## Where to try assistance across the lifecycle

| Stage | Useful assignment | Who or what settles it |
| --- | --- | --- |
| Requirements | Find ambiguous limits and propose examples | The owner decides whether 100 qualifies and whether a header counts. |
| Design | Trace callers and suggest where to count records | An engineer checks the [parser boundary](imports.md) with a quoted newline. |
| Implementation and maintenance | Draft an adapter for unusual callers | Use a [mechanical rewrite](maintenance.md) for known shapes. Test zero and omitted values separately. |
| Testing and review | Suggest cases the author missed | An independent reviewer holds the expected behavior fixed and checks [which tests ran](../LEARN.md). |
| Security and release | Summarize changed permissions and affected teams | The release owner checks the exact build, current approval and scan before [staging deployment](release.md). |
| Operations and recovery | Assemble an incident timeline | The operator checks the [receiver record](release.md#recover-after-a-timeout) before retrying. |

A feature that calls a model after release raises another question. [Test its behavior on user inputs](runtime.md) even if engineers wrote every line by hand.

## Run a pilot you can stop

Choose one recurring task and freeze a comparable set of tickets. Include awkward examples and changes the team ultimately rejects. Give each route the same requirement, review standard and observation window. Log author time, tool charges, review, corrections, manual fallback and defects discovered after release. Count each accepted change once.

Compare total cost per accepted change, lost acceptances and serious defects. Check who is waiting for review. A cheaper draft can still lengthen the queue. Keep the existing process available and stop the trial on a safety breach. If the result survives a second set of tickets, [check each team separately](adoption.md) before expanding.

[Design a delivery process](factory.md) · [Return to the engineering map](map.md) · [Try the release check](../README.md#try-it-in-60-seconds)
