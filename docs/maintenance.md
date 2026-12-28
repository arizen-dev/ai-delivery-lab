# Retire an old API without changing its callers’ behavior

[Engineering map](map.md) · [Development workflow](development.md) · [Release and recovery](release.md)

A support screen calls `read(0)` to check for messages without waiting. Another caller uses `read()` and accepts the old interface’s two-second default. Zero is an explicit instruction. Omission asks the interface to supply its default. Treating both as “no value” turns the immediate check into a wait.

The replacement client, `fetch(*, timeout_ms=5000)`, accepts milliseconds and defaults to five seconds for new callers. Existing callers still expect whole nonnegative seconds and the old default. One plug-in still uses the keyword form and upgrades on its own schedule. A compatibility wrapper keeps the old interface and translates each call.

| Existing call | Required behavior | Call inside the wrapper |
| --- | --- | --- |
| `read(0)` | Check immediately | `fetch(timeout_ms=0)` |
| `read()` | Wait up to two seconds | `fetch(timeout_ms=2000)` |
| `read(seconds=3)` | Wait up to three seconds | `fetch(timeout_ms=3000)` |

A **codemod** is a program that rewrites source code. Once you verify which function `read` names, the program can replace a literal call such as `read(3)` with `fetch(timeout_ms=3000)`. The exercise assumes that identity. Leave omitted arguments, values calculated at runtime and calls on another object for the wrapper or manual review. Which of `read(0)`, `read()` and `other.read(3)` should this narrow rewrite change?

## Split the change by what you know

| Path | Use it for | Evidence before merge |
| --- | --- | --- |
| Deterministic codemod | Many calls to the known symbol with the same literal argument shape | Inventory of changed and skipped sites, expected diff, a second pass with zero changes |
| Compatibility wrapper | External callers, values computed at runtime and omitted defaults | Old signature, approved behavior, exact arguments observed at the new boundary |
| Bounded assistant proposal | A small adapter where old and new conventions differ | Reviewer-owned examples and the same controls as a hand-written adapter |

For one wrapper, a direct edit is a good baseline. If using an assistant, give it the pinned client signature, the approved compatibility rule and one representative caller. Request a diff limited to the adapter. Keep the tests, dependencies and release settings outside its write scope. Ask it to flag any rule it cannot translate. Python treats zero as false, so `(seconds or 2) * 1000` sends 2,000 milliseconds for an immediate check.

## Rehearse the migration offline

Run this block in a shell with CPython 3.12. It uses the standard library, rewrites only the supplied expression strings and performs no I/O beyond printing. The assistant proposal is a fixed example. No model runs.

```sh
python3 -ESB - <<'PY'
import ast

# Reviewer-owned expectations, recorded before looking at either implementation.
sites = {
    "read(3)": "fetch(timeout_ms=3000)",
    "read(0)": "fetch(timeout_ms=0)",
    "read()": "read()",
    "read(seconds=delay)": "read(seconds=delay)",
    "other.read(3)": "other.read(3)",
}
cases = [((), {}, 2000), ((0,), {}, 0), ((), {"seconds": 3}, 3000)]

def rewrite(source):
    call = ast.parse(source, mode="eval").body
    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
            and call.func.id == "read" and len(call.args) == 1 and not call.keywords):
        arg = call.args[0]
        if isinstance(arg, ast.Constant) and type(arg.value) is int and arg.value >= 0:
            return f"fetch(timeout_ms={arg.value * 1000})"
    return source

def fetch(*, timeout_ms=5000):
    return timeout_ms  # Observe the value crossing the client boundary.

def proposed(seconds=2):
    return fetch(timeout_ms=(seconds or 2) * 1000)

def read(seconds=2):
    return fetch(timeout_ms=seconds * 1000)

for original, wanted in sites.items():
    actual = rewrite(original)
    assert actual == wanted and rewrite(actual) == actual
    print("changed" if actual != original else "kept", original, "->", actual)

for fn in (proposed, read):
    values = [fn(*args, **kwargs) for args, kwargs, _ in cases]
    expected = [want for _, _, want in cases]
    print(fn.__name__, values, "PASS" if values == expected else "HOLD")
    if fn is read:
        assert values == expected
    else:
        assert values == [2000, 2000, 3000]
PY
```

Two direct calls change. Three stay untouched. The proposal prints `[2000, 2000, 3000] HOLD`. The repaired wrapper prints `[2000, 0, 3000] PASS`. The command exits successfully when it reproduces **both** results. Dropping the wrapper and calling `fetch()` would silently add three seconds to the old default.

The [Python syntax tree](https://docs.python.org/3/library/ast.html) identifies the call shape. The rewrite assumes the bare name `read` was already resolved to this client. Real code can shadow or alias a name. Use symbol-aware tooling or inspect imports and scope before applying edits. The snippet checks generated expressions and wrapper arguments separately. It does not execute rewritten source, enforce invalid-input behavior or measure network timeouts. Test the actual client in isolation before rollout.

## Diagnose the disagreement

| Symptom | Cheapest discriminating check | Owner and reversal |
| --- | --- | --- |
| The suggested wrapper calls `fetch(timeout=...)` and raises an unexpected-keyword error | Inspect the installed signature and lockfile revision. Compare them with the declaration supplied to the assistant. | Engineer refreshes stale API context and reruns the same acceptance cases. |
| The call succeeds but sends 5,000 ms on omission | Compare the maintained public contract with the edition used to derive the examples. The new client’s default only describes that client. | API owner confirms the two-second promise or supplies an approved superseding rule and migration date. Hold conflicting editions. |
| Only zero produces the wrong value | Compare the literal rewrite with the wrapper at zero. Inspect truth-value fallback in the diff. | Reviewer rejects the shortcut. Keep zero as a regression case even after other sites move. |

If the owner formally changes the default for **new callers only**, keep the two-second expectation for the plug-in. Add a separate native-client test for five seconds. Changing a shared assertion would hide the compatibility break.

## Count the work and plan the exit

Suppose 40 eligible calls take three minutes each to change and review by hand. A codemod takes 45 minutes to prepare and one minute per changed site to inspect. That is 120 versus 85 minutes, a 35-minute saving before integration. At 22 sites the edit costs 66 minutes by hand and 67 with the tool. Include skipped-site review and the adapter’s maintenance in the plan. If an assistant saves ten drafting minutes but adds fifteen review minutes, the team spends five minutes more. Record actual review and rework time per accepted change in the [team worksheet](../FIELD_GUIDE.md#team-decision-record).

Ship the wrapper first while the previous client remains available. Migrate one caller group, watch immediate-check failures and timeout rates separately, then widen. If zero begins waiting, stop the batch and revert the affected call sites to the last verified adapter. If that adapter caused the regression, restore the previous client and wrapper together after moving any new-only callers back. Replay the three boundary cases and check an unaffected plug-in.

Retire the adapter only when the owner’s support window closes, known external callers have migrated and representative usage records show no legacy calls. Missing telemetry leaves that decision open.
