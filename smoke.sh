#!/usr/bin/env bash
# Run from the checkout or extracted sdist with Python 3.12 and uv 0.13.5.
set -euo pipefail
unset PYTHONPATH PYTHONHOME
export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never PYTHONNOUSERSITE=1
# Keep a new directory only when requested for a subsequent review.
if (( $# == 0 )); then
    work=$(mktemp -d)
    trap 'rm -rf -- "$work"' EXIT
elif (( $# == 1 )) && [[ "$1" = /* ]]; then
    mkdir -m 700 -- "$1"
    work=$1
else
    echo "Usage: bash smoke.sh [NEW_ABSOLUTE_DIRECTORY]" >&2
    exit 2
fi
uv build --out-dir "$work/dist"
mkdir "$work/suite"
tar -xzf "$work"/dist/*.tar.gz --strip-components=1 -C "$work/suite"
for entry in smoke.sh *.md *.py cedar.json docs benchmarks examples src; do
    diff -ru --exclude=__pycache__ "$entry" "$work/suite/$entry"
done
# Neither the checkout nor unpacked package may supply imports, including in children.
mv "$work/suite/src/ai_delivery" "$work/excluded-src"
cd "$work/suite"
expect() {
    local expected=$1 status=0
    shift
    "$@" || status=$?
    test "$status" -eq "$expected"
}
for kind in wheel sdist; do
    if [[ $kind == wheel ]]; then artifact=("$work"/dist/*.whl); else artifact=("$work"/dist/*.tar.gz); fi
    uv venv --python 3.12 "$work/$kind"
    bin="$work/$kind/bin"
    uv pip install --python "$bin/python" --no-deps "${artifact[@]}"
    "$bin/python" -IB - <<'PY'
from pathlib import Path
import sysconfig
import ai_delivery.cli as cli
path = Path(cli.__file__).resolve()
expected = Path(sysconfig.get_path("purelib")).resolve() / "ai_delivery" / "cli.py"
if path != expected:
    raise SystemExit(f"Unexpected CLI import: {path}")
reference = Path("../excluded-src")
def modules(directory):
    return {f.name: f.read_bytes() for f in directory.glob("*.py")}
if modules(path.parent) != modules(reference):
    raise SystemExit("Installed modules differ from the source distribution")
print("Installed CLI", path)
PY
    expect 0 "$bin/ai-delivery" audit-prs examples/prs.json --reviewer-ceiling 2 | grep -F 'PASS | observed review load fits'
    expect 1 "$bin/ai-delivery" check-release examples/policy.json examples/receipts.json --at 2026-03-10T10:00:00Z | grep -F 'orders | HOLD | skills mismatch'
    "$bin/ai-delivery" review-pr --help | grep -F 'spoof-retry'
done
"$work/wheel/bin/python" -I -B -m unittest discover -s . -v
