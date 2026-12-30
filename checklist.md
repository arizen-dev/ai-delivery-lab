# Review record

[Practice on a patch](FIELD_GUIDE.md#make-the-calls) · [Trace the rollout](FIELD_GUIDE.md#from-approval-to-recovery) · [Engineering map](docs/map.md)

## Can we merge?

- Which rule did the owner approve? Link to its version outside the patch. Resolve conflicting versions with the owner.
- Which input distinguishes the rules? Take the expected result from the approved rule.
- Did the implementation change, the assertion, or both? Compare the original check with the independent boundary case.
- Which repository, revision and build did the tests cover? What would invalidate that evidence?

## Can we release?

- Which approvals, checks and exceptions are still valid at execution time?
- Who can resolve a hold? Which result would make the release owner reverse the decision?

Keep the merge and release decisions separate. Save the command and evidence for each. Use fictional identifiers in practice. A self-reported result cannot authenticate a reviewer or a build.
