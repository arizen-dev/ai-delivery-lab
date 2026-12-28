# Review record

[Practice on a patch](FIELD_GUIDE.md#make-the-calls) · [Trace the default rollout](FIELD_GUIDE.md#from-approval-to-recovery) · [Engineering map](docs/map.md)

- What did the owner approve? Record the rule, version and source outside the patch. If versions conflict, request clarification.
- Which input distinguishes the rules? Write down the expected result before reading the proposed test.
- What changed in implementation, assertions or both? Run the unchanged check and the independent boundary case.
- Which repository, revision and build does the evidence cover? What would invalidate it?
- At execution, which approvals, required checks and exceptions are still valid? Record who can resolve a hold.
- Record the merge and release decisions separately. Include the replay command and the observation that would reverse each decision.

Use fictional identifiers for practice. A self-reported result cannot authenticate a reviewer or a build.
