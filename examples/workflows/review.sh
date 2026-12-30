#!/usr/bin/env bash
# Run from the trusted checkout. Read the downloaded evidence as data only.
set -euo pipefail
export LC_ALL=C
: "${RUNNER_TEMP:?}" "${GITHUB_STEP_SUMMARY:?}" "${GITHUB_OUTPUT:?}"
case "$1" in
  cost-gate|pr-comment) format=pr-comment ;;
  sarif) format=sarif ;;
  *) exit 2 ;;
esac
if ! [[ "$ATTEMPTS" =~ ^[1-9][0-9]{0,2}$ ]]; then
    echo "INCONCLUSIVE | supply the protected count of 1–999 attempts" >&2
    exit 2
fi
records="$RUNNER_TEMP/evidence"
earlier=()
for ((i=1; i<ATTEMPTS; i++)); do
    earlier+=(--earlier "$records/$i.xml" "$records/$i.json")
done
# No pip install or execution of PR files. Run the existing CLI from trusted src.
cd src
report=$(mktemp "$RUNNER_TEMP/review.XXXXXXXX")
code=0
python3.12 -ESB -m ai_delivery.cli review-pr \
    "$records/change.patch" "$records/$ATTEMPTS.xml" \
    --binding "$records/$ATTEMPTS.json" --baseline "$records/baseline.xml" \
    --artifact "$records/build.zip" --attempts "$ATTEMPTS" "${earlier[@]}" \
    --max-retries 1 --max-slowdown-ms "$SLOWDOWN_MS" \
    --metrics "$records/metrics.json" --max-cost-increase-cents "$COST_CENTS" \
    --max-latency-increase-ms "$LATENCY_MS" --format "$format" >"$report" || code=$?

# A failed runner cannot stand in for a valid HOLD.
if ! jq -se --argjson code "$code" --arg format "$format" '
    length == 1 and (.[0] |
      (if $format == "sarif" then select(.version == "2.1.0") | .runs[0].properties
       else select(.version == 1 and (.body | type) == "string") end) |
      (.rehearsal == null and .exit_code == $code and
       (.verdict == ["PASS","HOLD","INCONCLUSIVE"][$code]) and ($code <= 2)))
' "$report" >/dev/null; then
    echo "INCONCLUSIVE | missing or inconsistent review" >&2
    exit 2
fi
case "$1" in
    sarif)
        jq -r '.runs[0].properties | "## Pull request evidence · \(.verdict)"' "$report" >>"$GITHUB_STEP_SUMMARY"
        ln "$report" "$RUNNER_TEMP/review.sarif"
        echo 'produced=true' >>"$GITHUB_OUTPUT"
        ;;
    *)
        jq -er '.body' "$report" >>"$GITHUB_STEP_SUMMARY"
        if [[ "$1" == pr-comment ]]; then
            printf 'comment=%s\n' "$(jq -ac '{body}' "$report")" >>"$GITHUB_OUTPUT"
        fi
        ;;
esac
exit "$code"
