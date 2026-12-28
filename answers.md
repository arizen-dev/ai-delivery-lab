# Check your reasoning

[Read the original cases](FIELD_GUIDE.md#make-the-calls) · [Check the evidence](FIELD_GUIDE.md#check-the-case) · [Engineering map](docs/map.md)

**Merge.** Both patches pass their own tests. They agree on 99 and 101, accepting the first and rejecting the second. The approved rule settles the disputed case at 100. “Up to 100” selects A, which accepts it. An approved change to “under 100” would select B, which rejects it. If the owner cannot establish which rule applies, pause for review. The independent test gets its expected result from that rule.

**Release.** At tick 2 the exception applies. At tick 3 it has expired even though the build approval remains valid. Passing the missing test removes the need for the exception. A changed build needs fresh approval. At tick 5 the approval itself expires.

Of the 37 constructed cases, 30 initially qualify. When the release owner checks again at execution, eight of those 30 go on hold and 22 remain eligible. The exercise deliberately includes exceptions and withdrawals, so those proportions cannot predict incident rates.

**Expand or pause.** Keep Amber as the control. Coral earns another limited trial at $9 per accepted change. Blue used the assistant most often, yet accepted two fewer changes at the same $10 per acceptance. Stop Blue’s pilot. Jade’s decision must wait for the missing rework cost. Violet’s safety incident stops its pilot even at $8.72 per acceptance. The exercise uses fictional figures throughout. It measures no real team’s productivity, spending or safety.

**Rollback drill.** Reverting the shared default moves four teams. Pinning versions changes only Blue. This isolated rehearsal does not clear Violet to resume. Keep it suspended until the incident owner resolves the issue and the release is reassessed.

**Reversal.** Change only Blue’s accepted count from 88 to 91. Its unit cost falls below $10 and the recommendation changes to continue. Missing approval still requires review. This sensitivity check does not show that the extra acceptances can be achieved.

**Architecture.** The approved rule and the patch are separate inputs to the reviewer. A second check binds a build digest to the current approval and exception. Team owners control the version of the review instructions. The pilot decision uses a separate matched ledger. These are linked decisions in a tabletop exercise. The scripts do not pass real deployment events between stages.

**For a real assessment.** First identify who owns the acceptance rule, which evidence survives a change and who can stop a release. Sample one recent decision with permission. Report the missing controls and the cheapest test that could justify resuming. For ongoing oversight, compare the next matched window, unresolved exceptions and rollback readiness with the accountable director. The delivery team retains execution authority.

Close the assessment with a recommendation to resume or hold and a test that could change it. Consider ongoing advisory only when a named director faces recurring decisions and can supply comparable review periods. End the review cycle when it no longer changes a decision.
