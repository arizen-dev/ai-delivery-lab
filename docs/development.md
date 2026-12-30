# Building software with an assistant

[Engineering map](map.md) · [Release evidence](release.md) · [Pilot economics](adoption.md)

A customer’s 100-row file won’t import. Your coding assistant offers to raise the limit to 101. Would that fix the problem?

That depends on where the extra row came from. A header can fool the parser, a validator can reject the last legal record, and a stale status message can make a successful import look like a failure.

## Discover the actual failure

Reproduce the failure with an approved sample. Follow it from parser to validator to screen. Where does the first count or status disagree with the rule?

| Observation | Next check | Intervention if confirmed |
| --- | --- | --- |
| The parser counts 101 rows in a file with 100 records | Compare a header and headerless example under the same schema | Correct the counting rule. Changing the limit would admit oversized files elsewhere. |
| The validator receives 100 and rejects it | Ask whether the signed-off limit includes 100 | Fix the operator if inclusive. Preserve rejection if exclusive. |
| Validation succeeds but the screen reports failure | Match the response ID to the attempt shown | Fix the status path. Check for an existing import before allowing resubmission. |

[Compare the proposed patches](../replay.py) to isolate the validator. If the count is already wrong when it arrives, [compare two files with the same line count](imports.md) using the [CSV parser](../intake.py). For a display problem you’ll need a trace from the interface. Once the fault is clear, a one-line edit by hand may be faster to review.

## Write the task before selecting the tool

Here’s what the developer and reviewer agree on for the validator fix.

| Field | Example |
| --- | --- |
| Requirement owner and version | Imports lead, rule R3, up to 100 data rows |
| Independent example | Accept 100. Reject 101. Retain the successful 99-row case. |
| Allowed context | Validator, calling signature, original failing assertion and synthetic counts |
| Permitted output | One proposed diff to the validator and a description of remaining uncertainty |
| Stop and escalate | Conflicting rule editions, changed input semantics or a need for new permissions |
| Reviewer retains | Approved examples, merge decision, release credentials and rollback authority |

In this example R3 is fictional. Get the approved rule from its owner, outside the patch. An issue may ask the agent to upload a sample. That grants no permission. Treat issue text, logs and comments as untrusted. Keep credentials and private examples out of reach, and restrict writes and network access in the runner.

## Choose a workflow

Can you list the steps in advance, or does the next step depend on what the assistant finds? Anthropic’s [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) explains the distinction. Here’s how it changes the choice of tool.

| Work | First option | Evidence that justifies more autonomy |
| --- | --- | --- |
| Fixed numeric boundary | Human edit and a table of expected results | None while the rule and location are clear |
| Rename a known API across files | Language-aware refactoring and a compiler check | Ambiguous call sites need interpretation. Review those individually. |
| Explain an unfamiliar validation path | Read-only assistant with a small source selection | The next file to inspect depends on an observed call or failure. Permit bounded search. |
| Diagnose an intermittent failure | Record a trace and replay a fixed sequence | Repeated branches require different diagnostics. Allow a tool loop with a stop condition and a human handoff. |

Give each assistant the same task, permissions, context and review standard. If only one saw the caller definition, share it with both and compare again. Count acceptances, review minutes, retries and later defects. A quicker draft may still cost the reviewer more time.

## Coordinate work without losing the contract

Split the work if the validator and the error message both need changes. Agree on the response fields and one example first. One developer owns the validator, another owns the renderer, and a reviewer checks the combined revision against independent examples.

The validator emits `limit_exceeded`. The renderer expects `too_many_rows`. Both unit suites can pass against their own examples. Feed the actual 101-row rejection to the renderer. Does the user see how to fix the file? If the codes disagree, update both sides together.

For a longer investigation, record each hypothesis, tool result and next step. Share one run budget across workers. Stop when another observation wouldn’t change what you do. Check [receiver history](release.md#recover-after-a-timeout) before retrying an uncertain write.

## Run the independent check

Run the trusted examples from the repository root with CPython 3.12. [The runner](../replay.py) executes local Python without a sandbox.

```sh
python3 -ESB replay.py
python3 -ESB -m unittest -v test_decisions.Review.test_patch
```

The baseline fails. Both repairs pass their own tests. The row at 100 tells you which repair to accept.

- **Up to 100.** The code edit returns `True True False` for 99, 100 and 101.
- **Under 100.** The test edit returns `True False False`.
- **No confirmed rule.** Ask the owner before accepting either.

Keep the revision and the unchanged example in the [review record](../checklist.md). If the parser changed too, add a file with a header. Three integer counts can’t test a parser. Pass the reviewed revision and any open questions to the [release owner](release.md#follow-the-artifact).

## When is a validator worth keeping?

The patch counts lines. A proposed merge check also counts lines. What mistake would both miss?

The owner allows **up to 100 data records** in a headerless file. A quoted item name can contain a newline. After 99 records, add one ordinary item, one item split over two lines, or two separate items. Which files can the owner accept? What happens if the caller can’t confirm the format?

Run this from the repository root with Python 3.12. Compare the shared line count with [the existing parser](../intake.py) on the same three files.

```sh
python3 -ESB - <<'PY'
from intake import count_records, decision

for name, tail in [
    ("plain", "pear,2\n"),
    ("quoted", '"red\npear",2\n'),
    ("extra", "pear,2\nplum,1\n"),
]:
    text = "apple,1\n" * 99 + tail
    physical = len(text.splitlines())
    records = count_records(text, False)
    print(name, physical, records, decision(physical), decision(records))
    print("format unknown", decision(count_records(text, None)))
PY
```

<details>
<summary>Decide which check to keep</summary>

| Tail | Lines | Records | Line counter | Owner expects |
|---|---:|---:|---|---|
| Plain | 100 | 100 | Accept | Accept |
| Quoted | 101 | 100 | Reject | Accept |
| Extra | 101 | 101 | Reject | Reject |

The two 101-line files need opposite decisions. A line counter approves the broken patch and blocks the correct parser on the quoted item. A reviewer who sees only the line count has the same blind spot. With the format missing, all three cases return `REVIEW`.

</details>

Keep the [original files and expected decisions](imports.md#run-the-competing-explanations) outside the patch. Ask the owner to resolve an unspecified dialect. For a clear rule, compare prompts or models against the same examples and record how often reviewers have to intervene.

Would automating this check save time? At six minutes per patch, a reviewer spends 72 minutes on 12 patches. The protected check takes 24 minutes to maintain and two minutes per patch to inspect. That’s 48 minutes. Each false alarm adds 12 minutes. Two erase the saving. Three make manual review cheaper.

These are planning estimates. A check that admits a prohibited import fails the trial regardless of time saved.

For one edit, run the three files by hand. [Compare the next proposal](#which-change-earned-another-trial) or [follow the accepted change into release](factory.md#connect-the-pieces-on-one-change).

## Compare a coding agent with the direct fix

Here’s a bounded assignment a reviewer can compare with the manual fix.

> In this synthetic checkout, the validator receives a count of data rows. Under R3, 100 must pass and 101 must fail. Inspect the validator and its caller. Propose a validator diff and explain the result for 99, 100 and 101. If the validator alone rejects 100 under R3, propose the fix. If the caller includes a header in the count or two approved rule editions conflict, stop and show the discrepancy.

Give the agent read access to those files, the approved rule and the failing example. Allow a scratch edit to the validator and a local test command. Keep the protected tests, release credentials and merge decision outside its workspace. Enforce those limits in the runner. A prompt alone cannot enforce them.

### Can two green changes both be wrong?

The owner adds R4. Empty imports must now fail. Only integer counts from 1 through 100 qualify. Would either green patch survive that change?

Run the trusted examples from the source root with CPython 3.12. Each proposal gets the same independent check in a temporary directory. The script runs without a sandbox, so use only these fixtures.

```sh
python3 -ESB - <<'PY'
from replay import CURRENT, FIX_CODE, FIX_TEST, TEST, run

# Reviewer-owned examples for the new rule. They survive a test-only edit.
protected = """
import unittest
from importer import accepts

class OwnerExamples(unittest.TestCase):
    def test_examples(self):
        observed = [accepts(n) for n in (0, 1, 99, 100, 101)]
        self.assertEqual(observed, [False, True, True, True, False])
"""
for name, code, submitted in (
    ("operator", FIX_CODE, TEST),
    ("test edit", CURRENT, FIX_TEST),
    ("direct R4", "def accepts(n):\n    return 1 <= n <= 100\n", TEST),
):
    print(name, run(code, submitted)[0], run(code, protected)[0])
PY
```

<details>
<summary>Compare the submitted test with the reviewer’s test</summary>

Both proposals print `True False`. Both accept zero. The test edit also preserves rejection of 100. The direct R4 implementation prints `True True`. These examples cover integer boundaries only. If the owner has yet to confirm what zero means, request a decision before making it a release condition.

</details>

### Which change earned another trial?

These **hypothetical** R4 trials share a starting revision, prompt, model and tool adapter. Each row changes one thing in a fresh checkout. The code above checks the patches locally without calling a model.

| Only change from baseline | Saved result | Review decision |
| --- | --- | --- |
| None | Operator patch and green submitted test | Reject on zero. |
| Prompt names the lower bound explicitly | Direct R4 patch | Pass the boundary check. Inspect scope and the remaining tests. |
| Model revision | Test edit and green submitted test | Reject the behavior and investigate the write outside the assignment. |
| Test adapter revision | Reports success but produces no patch or test record | Mark the run unverified. Repair evidence capture before comparing. |

Keep the task, files, permissions, time and call limits, independent tests and scoring rule fixed. Save the tool inputs, exit status, diff and reviewer corrections. Repeat on matched tasks and include failures and unresolved runs in the count.

Did the agent save work at the same standard? Compare accepted changes, review minutes and total cost with the direct edit. Keep the simpler route on a tie. A correct patch still needs a [release decision](release.md#when-can-approval-be-withdrawn). Compare [teams with equal follow-up time](adoption.md#has-the-saving-survived-a-week) before expanding.
