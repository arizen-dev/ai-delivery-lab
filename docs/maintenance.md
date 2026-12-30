# Retire an old API without changing its callers’ behavior

[Engineering map](map.md) · [Development workflow](development.md) · [Release and recovery](release.md)

A support screen calls `read(0)` to check for messages immediately. A plug-in calls `read()` and expects a two-second wait. If a migration treats both arguments as missing, the screen hangs for two seconds.

The replacement, `fetch(*, timeout_ms=5000)`, uses milliseconds and defaults to five seconds. Existing callers still use whole nonnegative seconds. One plug-in passes the argument by name and upgrades on its own schedule. A wrapper can translate all three calls while those clients migrate.

| Existing call | Required behavior | Call inside the wrapper |
| --- | --- | --- |
| `read(0)` | Check immediately | `fetch(timeout_ms=0)` |
| `read()` | Wait up to two seconds | `fetch(timeout_ms=2000)` |
| `read(seconds=3)` | Wait up to three seconds | `fetch(timeout_ms=3000)` |

A **codemod** rewrites source code. For a known client, a literal `read(3)` can become `fetch(timeout_ms=3000)`. An omitted argument, a value computed at runtime or a call on another object needs the wrapper or a manual review. Which calls can you safely rewrite in bulk?

## Split the change by what you know

| Path | Use it for | Evidence before merge |
| --- | --- | --- |
| Deterministic codemod | Many calls to the known symbol with the same literal argument shape | Inventory of changed and skipped sites, expected diff, a second pass with zero changes |
| Compatibility wrapper | External callers, values computed at runtime and omitted defaults | Old signature, approved behavior, exact arguments observed at the new boundary |
| Bounded assistant proposal | A small adapter where old and new conventions differ | Reviewer-owned examples and the same controls as a hand-written adapter |

For one wrapper, compare the proposal with a direct edit. Give the assistant the installed client signature, the compatibility rule and one caller. Keep the change inside the adapter. A reviewer owns the tests, dependencies and release settings. Watch the shortcut `(seconds or 2) * 1000`. Python treats zero as false, so it turns an immediate check into a two-second wait.

## Rehearse the migration offline

Run this block with CPython 3.12. It rewrites five expression strings in memory and prints the arguments the client would receive. The proposed adapter is a fixed example.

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

The [Python syntax tree](https://docs.python.org/3/library/ast.html) identifies the call shape. It cannot settle which `read` a bare name refers to here. Check imports, aliases and shadowing first. The example inspects generated expressions and wrapper arguments separately. Test the actual client in isolation for invalid input and network timeouts before rollout.

## Diagnose the disagreement

| Symptom | Cheapest discriminating check | Owner and reversal |
| --- | --- | --- |
| The suggested wrapper calls `fetch(timeout=...)` and raises an unexpected-keyword error | Inspect the installed signature and lockfile revision. Compare them with the declaration supplied to the assistant. | Engineer refreshes stale API context and reruns the same acceptance cases. |
| The call succeeds but sends 5,000 ms on omission | Compare the maintained public contract with the edition used to derive the examples. The new client’s default only describes that client. | API owner confirms the two-second promise or supplies an approved superseding rule and migration date. Hold conflicting editions. |
| Only zero produces the wrong value | Compare the literal rewrite with the wrapper at zero. Inspect truth-value fallback in the diff. | Reviewer rejects the shortcut. Keep zero as a regression case even after other sites move. |

If the owner formally changes the default for **new callers only**, keep the two-second expectation for the plug-in. Add a separate native-client test for five seconds. Changing a shared assertion would hide the compatibility break.

## Count the work and plan the exit

At three minutes per manual edit, 40 calls take 120 minutes. The codemod takes 45 minutes to prepare and one minute per site to inspect, or 85 minutes total. At 22 sites the manual edit wins, 66 minutes to 67.

Include skipped sites, maintenance, integration and rework. Saving ten minutes of drafting while adding fifteen to review costs the team five minutes. Track [time per accepted change](../FIELD_GUIDE.md#team-decision-record).

Ship the wrapper while the old client is still available. Move one group first. Watch immediate checks separately from ordinary timeouts. If zero starts waiting, stop and revert those callers to the last verified adapter. If the adapter caused the regression, move new-only callers back before restoring the old client and wrapper together. Replay all three cases and check an unaffected plug-in.

Retire the adapter only when the owner’s support window closes, known external callers have migrated and representative usage records show no legacy calls. Missing telemetry leaves that decision open.
