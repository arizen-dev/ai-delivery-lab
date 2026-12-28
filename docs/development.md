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
