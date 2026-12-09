#!/usr/bin/env bash
# Scan live app + CI files. Inert teaching patch, tool downloads, and results excluded.
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.tools/bin:$PWD/.tools/venv/bin:$PATH"
export CHECKOV_SKIP_UPDATE_CHECK=true
export PYTHONWARNINGS=ignore
label="${1:-working-tree}"
if [[ ! "$label" =~ ^[a-zA-Z0-9_-]+$ ]]; then echo 'Use a simple result label'; exit 2; fi
out="results/raw/$label"
mkdir -p "$out"
printf 'tool\texit\tresult\n' > "$out/summary.tsv"
failed=0
run() {
  local name="$1"; shift
  if ! command -v "$1" >/dev/null; then
    printf '%s\t127\tMISSING\n' "$name" | tee -a "$out/summary.tsv"; failed=1; return
  fi
  "$@" > "$out/$name.log" 2>&1
  local code=$?
  local state=PASS
  if [[ $code -ne 0 ]]; then state=FINDINGS_OR_ERROR; failed=1; fi
  printf '%s\t%s\t%s\n' "$name" "$code" "$state" | tee -a "$out/summary.tsv"
}
run semgrep semgrep scan --config .semgrep.yml --metrics=off --error --json app
run gitleaks gitleaks dir app --config .gitleaks.toml --redact --no-banner --report-format json --report-path "$out/gitleaks.json"
run trufflehog trufflehog filesystem app .github --no-update --no-verification --results=verified,unverified,unknown --fail --json --exclude-paths .trufflehog-exclude
run trivy-fs trivy fs --scanners vuln,secret --exit-code 1 --format json --output "$out/trivy-fs.json" app
run trivy-config trivy config --exit-code 1 --format json --output "$out/trivy-config.json" app
run osv osv-scanner scan source --recursive --format json app
run checkov checkov -d . --framework terraform dockerfile github_actions openapi --skip-path .tools --skip-path results --skip-path '(^|/)pr/' --skip-path .github/workflows-private --compact --output json
PREVIEW_WORKFLOW=""
if [[ -f .github/workflows/preview.yml ]]; then PREVIEW_WORKFLOW=.github/workflows/preview.yml; fi
run actionlint actionlint -shellcheck= ../.github/workflows/*.yml .github/workflows-private/*.yml ${PREVIEW_WORKFLOW:-}
printf '\nRaw output: %s\nNonzero exits can be findings OR infrastructure errors; inspect logs.\n' "$out"
exit "$failed"
