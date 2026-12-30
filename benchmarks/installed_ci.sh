#!/usr/bin/env bash
# Reproduce one real test-only change using two pinned, trusted Git trees.
# Requires a local Replay clone and cached build and test dependencies.
set -euo pipefail
umask 077
if [[ $# != 2 ]]; then
    echo "Usage: bash benchmarks/installed_ci.sh REPLAY_CLONE NEW_DIRECTORY" >&2
    exit 2
fi
repo=$(cd -- "$1" && pwd -P)
mkdir -- "$2"
out=$(cd -- "$2" && pwd -P)
unset PYTHONHOME PYTHONPATH PYTEST_ADDOPTS
export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
old=97a3bb8c391973c97350923b4e76f42843ef59d6
new=65e481f91ab8be98db9aa351dafe835962a61b4c
git_here() { git --no-replace-objects -C "$repo" "$@"; }
test "$(git_here rev-parse "$new^")" = "$old"
test "$(git_here diff --name-only "$old" "$new")" = tests/test_drift.py
git_here diff --no-ext-diff --no-textconv --src-prefix=a/ --dst-prefix=b/ \
    "$old" "$new" > "$out/fix.patch"
mkdir "$out/source" "$out/before" "$out/after"
git_here archive "$new" | tar -xf - -C "$out/source"
git_here archive "$old" tests benchmarks docs | tar -xf - -C "$out/before"
git_here archive "$new" tests benchmarks docs | tar -xf - -C "$out/after"

# The changed file is outside the package. Run both test files against one wheel.
uv build --wheel "$out/source" --out-dir "$out/dist"
uv venv --python 3.12 "$out/env"
py="$out/env/bin/python"
wheel=("$out"/dist/*.whl)
uv pip install --python "$py" "${wheel[0]}" pytest==9.2.0
"$py" -IB - <<'PY'
from pathlib import Path
import sysconfig
import retrieval_replay.cli as cli
path = Path(cli.__file__).resolve()
if not path.is_relative_to(Path(sysconfig.get_path("purelib")).resolve()):
    raise SystemExit("Expected the installed Replay wheel")
print("Installed Replay CLI", path)
PY
# An ordinary invocation can import benchmarks from the working directory.
suite() {
    "$py" "$1" -m pytest --import-mode=importlib --rootdir=. -p no:cacheprovider \
        -q tests/test_drift.py --junitxml="$out/$2.xml" > "$out/$2.log"
}
(
    cd "$out/before"
    suite -B baseline
    rc=0
    suite -IB isolated-before || rc=$?
    test "$rc" -eq 2
    grep -Fq "No module named 'benchmarks'" "$out/isolated-before.log"
)
(cd "$out/after" && suite -IB fixed)
echo "Before: ordinary run passed, isolated collection failed. After: isolated run passed."

# This local producer owns the inputs. In CI, a trusted runner seals its own
# records when the job finishes. Never let a patch author attest their own run.
"$py" -IB - "$out" "${wheel[0]}" <<'PY'
from hashlib import sha256
from pathlib import Path
import json
import sys
import xml.etree.ElementTree as ET

root, wheel = map(Path, sys.argv[1:])
def passed(name):
    cases = list(ET.parse(root / name).iter("testcase"))
    keys = {(c.get("classname"), c.get("name")) for c in cases}
    if len(cases) != 4 or len(keys) != 4 or any(len(c) for c in cases):
        raise SystemExit("Expected four unambiguous passing cases")
    return keys
if passed("baseline.xml") != passed("fixed.xml"):
    raise SystemExit("Case identities changed")
files = {"patch": root / "fix.patch", "junit": root / "fixed.xml", "artifact": wheel}
record = {k + "_sha256": sha256(p.read_bytes()).hexdigest() for k, p in files.items()}
(root / "fixed.json").write_text(json.dumps(record) + "\n")
PY

# Separate policy comparisons. The failed parent is not a retry of the child.
review() {
    ai-delivery review-pr "$out/fix.patch" "$out/fixed.xml" --format github \
        --binding "$out/fixed.json" --baseline "$out/baseline.xml" \
        --artifact "${wheel[0]}" --attempts 1 --max-slowdown-ms 1000 "$@"
}
review --html "$out/evidence.html" > "$out/evidence.md"
rc=0
review --protect tests/test_drift.py --html "$out/owner.html" > "$out/owner.md" || rc=$?
test "$rc" -eq 1
grep -Fq 'protected file changed' "$out/owner.md"
grep -Fq '4/4' "$out/owner.html"
echo "4/4 required tests passed. Evidence only: PASS. With test-owner policy: HOLD."
echo "Open $out/owner.html. This demonstration exits 0 when both predictions match."
