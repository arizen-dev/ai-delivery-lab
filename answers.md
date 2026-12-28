# Check your reasoning

[Read the original cases](FIELD_GUIDE.md#make-the-calls) · [Check the evidence](FIELD_GUIDE.md#check-the-case) · [Engineering map](docs/map.md)

**Merge.** Patch A accepts 99 and 100 and rejects 101. Patch B accepts only 99 of those three. Both pass their own tests. The approved inclusive rule selects A. A confirmed change to an exclusive rule selects B. Missing authority requires review. The extra test matters because its expected result comes from outside either patch.

**Release.** At tick 2 the exception applies. At tick 3 it has expired even though the build approval remains valid. Passing the missing test removes the need for the exception. A changed build needs fresh approval. At tick 5 the approval itself expires.

The 37 constructed cases include 30 initial approvals. Rechecking at execution holds eight previously approved cases. The other 22 stay eligible. The cases deliberately include exceptions and withdrawals. The ratio cannot predict the frequency of incidents.

**Expand or pause.** Keep Amber as the control. Continue the limited Coral pilot at $9 per accepted change. Blue had the highest use, but lost two outcomes and still cost $10 per acceptance. Hold Jade for rework costs. Stop Violet for the incident even at $8.72 per acceptance. These are simulated inputs for a decision exercise. No real team productivity, spending, or safety result was measured.

**Rollback drill.** Reverting the shared default moves four teams. Pinning versions changes only Blue. This isolated rehearsal does not clear Violet to resume. Keep it suspended until the incident owner resolves the issue and the release is reassessed.

**Reversal.** Change only Blue’s accepted count from 88 to 91. Its unit cost falls below $10 and the recommendation changes to continue. Missing approval still requires review. This sensitivity check does not show that the extra acceptances can be achieved.

**Architecture.** The approved rule and the patch are separate inputs to the reviewer. A second check binds a build digest to the current approval and exception. Team owners control the version of the review instructions. The pilot decision uses a separate matched ledger. These are linked decisions in a tabletop exercise. The scripts do not pass real deployment events between stages.

**For a real assessment.** First identify who owns the acceptance rule, which evidence survives a change and who can stop a release. Sample one recent decision with permission. Report the missing controls and the cheapest test that could justify resuming. For ongoing oversight, compare the next matched window, unresolved exceptions and rollback readiness with the accountable director. The delivery team retains execution authority.

Close the assessment with a recommendation to resume or hold and a test that could change it. Consider ongoing advisory only when a named director faces recurring decisions and can supply comparable review periods. End the review cycle when it no longer changes a decision.
