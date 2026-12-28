# Building software with an assistant

[Engineering map](map.md) · [Release evidence](release.md) · [Pilot economics](adoption.md)

Before assigning a fix to a coding assistant, the team needs to locate the failure and agree on how a reviewer will recognize a correct repair. That investigation also helps the developer decide whether to make the edit by hand.

Suppose a hundred-row file fails to import. Support wants fewer failures, the developer suspects a comparison error and the team lead wants to try a coding agent. The first useful check is where the file stopped.

## Discover the actual failure

Ask the operator for an approved reproduction with synthetic data. Follow the file from parser to validation to the message shown to the user. Record the row count at each boundary and the first place the result differs from the requirement.

| Observation | Next check | Intervention if confirmed |
| --- | --- | --- |
| The parser counts 101 rows in a file with 100 records | Compare a header and headerless example under the same schema | Correct the counting rule. Changing the limit would admit oversized files elsewhere. |
| The validator receives 100 and rejects it | Ask whether the signed-off limit includes 100 | Fix the operator if inclusive. Preserve rejection if exclusive. |
| Validation succeeds but the screen reports failure | Match the response ID to the attempt shown | Fix the status path. Check for an existing import before allowing resubmission. |

[The patch rehearsal](../replay.py) isolates the validator. To check whether the parser counted the header, [compare two files with the same line count](imports.md) using the [CSV exercise](../intake.py). Neither observes a live user interface. Keep a direct code change as the baseline. A one-line, well-specified correction may take less effort to write and review by hand than to delegate.

## Write the task before selecting the tool

A useful assignment for this example fits on a review card.

| Field | Example |
| --- | --- |
| Requirement owner and version | Imports lead, rule R3, up to 100 data rows |
| Independent example | Accept 100. Reject 101. Retain the successful 99-row case. |
| Allowed context | Validator, calling signature, original failing assertion and synthetic counts |
| Permitted output | One proposed diff to the validator and a description of remaining uncertainty |
| Stop and escalate | Conflicting rule editions, changed input semantics or a need for new permissions |
| Reviewer retains | Approved examples, merge decision, release credentials and rollback authority |

R3 is a fictional identifier. In a project, obtain the actual rule and revision outside the proposed patch. Treat retrieved issue text, generated logs and file comments as untrusted material. A request inside an issue to upload a sample file does not grant that permission. Exclude credentials and private examples at the tool boundary. Restrict writable paths and outbound access independently of the prompt.

## Choose a workflow

Use the structure of the work to decide how much control to delegate. Anthropic’s [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) describes predefined workflows and model-directed tool use. Apply that distinction to one concrete bottleneck.

| Work | First option | Evidence that justifies more autonomy |
| --- | --- | --- |
| Fixed numeric boundary | Human edit and a table of expected results | None while the rule and location are clear |
| Rename a known API across files | Language-aware refactoring and a compiler check | Ambiguous call sites need interpretation. Review those individually. |
| Explain an unfamiliar validation path | Read-only assistant with a small source selection | The next file to inspect depends on an observed call or failure. Permit bounded search. |
| Diagnose an intermittent failure | Record a trace and replay a fixed sequence | Repeated branches require different diagnostics. Allow a tool loop with a stop condition and a human handoff. |

When comparing assistants, hold the task, tool permissions, context and reviewer standard fixed. Record accepted changes, review minutes, retries and defects found later. A faster first draft can still lengthen the review queue. If adding a stronger model helps only because it received the missing caller definition, restore that definition in both runs before choosing.

## Coordinate work without losing the contract

Suppose the validator and the message both need work. Freeze the response fields and one example before splitting the tasks. Give one worker the validator and another the renderer. Keep an independent reviewer responsible for the boundary examples. One integrator owns the combined revision.

Suppose the validator now emits `limit_exceeded`, while the renderer still expects `too_many_rows`. Both unit suites can pass against their own fixtures. Send the actual validator result for 101 rows through the renderer and check the displayed remedy. If the contract changed, pause parallel edits, choose the supported code and update both sides together. Splitting a one-file comparison among several agents adds review cost without isolating work.

For a diagnostic loop, record the hypothesis, allowed tool, result and next decision at each turn. Share a run budget across workers. Stop when the same observation repeats without changing the next action. Reconcile ambiguous writes through the [receiver history](release.md#recover-after-a-timeout) before any retry.

## Run the independent check

From the repository root with CPython 3.12, use only the trusted examples. [The runner](../replay.py) executes local Python snippets without a sandbox.

```sh
python3 -ESB replay.py
python3 -ESB -m unittest -v test_decisions.Review.test_patch
```

The baseline fails its unit test, but both proposed repairs pass. To see which behavior changed, compare the values under `99/100/101`. The code change yields `True True False`. The test change yields `True False False`. The first matches “up to 100” and the second matches “under 100.” Without an approved rule, both require review.

Keep the [review record](../checklist.md) with the revision and the unchanged example. Add a held-out case drawn from a different failure mechanism, such as a header row, when the parser is in scope. Passing the three numeric inputs gives no evidence about that parser. Hand the reviewed revision and remaining gaps to the [release owner](release.md#follow-the-artifact).

## When is a validator worth keeping?

A team asks a coding assistant to fix an import limit. The proposed patch counts lines. A second checker also counts lines. The two agree. Would you let that checker block a merge?

The owner allows **up to 100 data records** in this headerless file. A quoted item name can contain a newline. Start with 99 records. Finish with one ordinary item, one item split over two lines, or two separate items. **Write the three expected decisions** before running the code. What changes if the caller cannot confirm the file format?

Run this from the repository root with Python 3.12. The line count stands in for both the patch and the proposed checker. Compare them with [the existing parser](../intake.py) against the owner’s examples.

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

The parser matches all three expectations. If agreement with the line counter is the gate, the broken patch passes and the correct parser gets blocked on the quoted item. A second reviewer using only the reported line count faces the same blind spot. Missing format information returns `REVIEW` in all three cases.

</details>

Keep the [raw fixtures and expected decisions](imports.md#run-the-competing-explanations) outside the proposed patch. Run each candidate on them. If a valid dialect is missing from the specification, ask the file owner to settle it. If candidates repeatedly fail a clear rule, try better examples or a stronger generator on the same fixtures. Count how often each proposal passes the independent check and how much review it takes.

**Price the check.** Suppose a reviewer spends six minutes per patch on this rule alone. For 12 patches that is 72 minutes. A protected check takes 24 minutes to maintain this cycle and two minutes per patch to inspect. Each unnecessary hold costs another 12 minutes. Across all 12 patches the check takes 48 minutes with no false holds, 60 with one and 72 with two. At equal defect detection, a third false hold makes manual review cheaper. These are planning assumptions. Record missed defects separately. A faster check that admits a prohibited import fails the trial.

For a one-off edit, a reviewer can run the three files by hand. Automate when repeated checks save time and preserve detection. [Compare the next proposal](#which-change-earned-another-trial) or [follow the accepted change into release](factory.md#connect-the-pieces-on-one-change).

## Compare a coding agent with the direct fix

An engineer can fix the comparison by hand. What evidence would justify letting an agent handle the next importer change? Start by giving it a task small enough to reject.

> In this synthetic checkout, the validator receives a count of data rows. Under R3, 100 must pass and 101 must fail. Inspect the validator and its caller. Propose a validator diff and explain the result for 99, 100 and 101. If the validator alone rejects 100 under R3, propose the fix. If the caller includes a header in the count or two approved rule editions conflict, stop and show the discrepancy.

Give the agent read access to those files, the approved rule and the failing example. Allow a scratch edit to the validator and a local test command. Keep the protected tests, release credentials and merge decision outside its workspace. Enforce those limits in the runner. A prompt alone cannot enforce them.

### Can two green changes both be wrong?

Suppose the owner adds R4. Empty imports must now fail. Accept integer counts from 1 through 100 inclusive. The proposed patches still target the original problem. Which would you accept under R4?

From the source root, run the trusted fixtures below with CPython 3.12. This adds an independent check in a temporary directory for each proposal. Keep the examples fixed while changing the code under test. Never run untrusted proposals in this unsandboxed exercise.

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

Take one baseline with a pinned prompt, model and tool adapter. Use a fresh checkout per attempt. The following are **hypothetical** records for R4. The exercise above checks patch behavior. It makes no model calls.

| Only change from baseline | Saved result | Review decision |
| --- | --- | --- |
| None | Operator patch and green submitted test | Reject on zero. |
| Prompt names the lower bound explicitly | Direct R4 patch | Pass the boundary check. Inspect scope and the remaining tests. |
| Model revision | Test edit and green submitted test | Reject the behavior and investigate the write outside the assignment. |
| Test adapter revision | Reports success but produces no patch or test record | Mark the run unverified. Repair evidence capture before comparing. |

Compare each row with the original configuration. Combining the new prompt and model would answer a different question. Keep the task, starting revision, accessible files, permissions, time and call limits, independent tests and scoring rule fixed. Record actual tool inputs, exit status, diff and reviewer corrections. Repeat variable runs on matched tasks. Include failed attempts and unresolved runs in the denominator.

Compare accepted changes, review minutes and total cost against the direct fix. Keep the direct route if the agent saves no work or weakens a control. A correct patch still needs a [separate release decision](release.md#when-can-approval-be-withdrawn). Compare [equally mature cohorts](adoption.md#has-the-saving-survived-a-week) before expanding.
