# Check your reasoning

[Original cases](FIELD_GUIDE.md#make-the-calls) · [Evidence](FIELD_GUIDE.md#check-the-case) · [Engineering map](docs/map.md)

## Which patch can merge?

Both patches pass their own tests. Both accept 99 rows and reject 101. **Only 100 separates them.** Under “up to 100,” choose A. If the owner has approved “under 100,” choose B. If the applicable rule is unclear, hold the change. The independent test takes its expectation from that rule.

## When can the build ship?

At tick 2 the exception covers the missing test. At tick 3 the exception expires while the build approval remains valid. Passing the test removes the need for the exception. A changed build needs fresh approval. At tick 5 the approval itself expires.

Of 37 constructed cases, 30 qualify initially. Rechecking at execution puts eight of those 30 on hold, leaving 22 eligible. The sample deliberately includes withdrawals and expiring exceptions. You cannot infer incident rates from it.

## Which team should expand?

| Team | Decision | Evidence |
|---|---|---|
| Amber | Keep the control | The comparison needs an unchanged team. |
| Blue | Stop | Despite the most frequent use, Blue accepted two fewer changes at the same $10 per acceptance. |
| Coral | Offer another limited trial | Cost fell to $9 per accepted change. |
| Jade | Wait | The rework bill is missing. |
| Violet | Stop | A safety incident overrides the $8.72 unit cost. |

Change only Blue’s accepted count from 88 to 91. With the same total cost, each acceptance now costs less than $10. The recommendation flips to continue. Remove approval and Blue still needs review. The figures illustrate the decision rule. They say nothing about how a real team could achieve those gains.

## What should roll back?

Reverting the shared default moves four teams. Changing Blue’s version alone leaves the other teams in place. Violet stays suspended until the incident owner resolves the issue and the release is reassessed.

## What would you check on a real team?

With permission, trace one recent change. Find the rule outside the patch, the build digest and its current approval, the team’s chosen review instructions and the cost record for the same period. Which missing item would stop release? Who can supply it?

The scripts model separate decisions. They exchange no live deployment events. A real team retains release authority and needs a way to restore the previous version. Repeat the assessment only when a new review period or unresolved exception could change the decision.
