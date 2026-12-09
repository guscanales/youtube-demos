# Protect main after the first successful GitHub run

Enable a ruleset targeting `main`, require a pull request and one human approval, dismiss stale approvals, require resolved review conversations, require up-to-date branches, and block force pushes and deletion. Require review of workflow changes with CODEOWNERS. Branch protection availability depends on repository visibility and plan.

Required PR checks for the public recording, using the exact names shown by the first run:

| Workflow | Job/check to select |
| --- | --- |
| TYC · Security | TYC · secrets |
| TYC · Security | TYC · semgrep |
| TYC · Security | TYC · trivy |
| TYC · Security | TYC · checkov |
| TYC · CodeQL | TYC · analyze, plus code scanning merge protection for new security alerts |
| TYC · Dependency Review | TYC · dependency-review |
| TYC · OSV PR | TYC · scan-pr / osv-scan, confirm the reusable workflow's displayed name |
| TYC · ZAP Baseline | TYC · zap, after calibrating passive findings on clean main |

For a free private copy require the four Security jobs and `OSV Private / osv`; omit CodeQL and dependency review. Select `zap` only when enabled on every PR. These demo checks only run for changes under `trust-your-code/**`. Requiring them globally can leave unrelated demo PRs waiting forever. Test the required-check strategy on unrelated demo PRs before enforcing it globally; a reviewed gate can report success for unrelated changes. Workflow names and explicit job names carry the `TYC · ` prefix. The reusable OSV job may add its own nested check name.

Status check names can differ from workflow display names; copy them from GitHub rather than creating guessed names that block every merge.

After configuring Sonar, require its Quality Gate only when every eligible PR has a token and analysis. Fork PRs intentionally skip Sonar because secrets are unavailable. Do not require optional 42Crunch or the default-branch-only Scorecard job. Avoid making every optional scanner mandatory before seeing a green baseline.

Successful CodeQL execution means analysis completed; it does not by itself block on an alert. Configure the repository's code scanning merge protection and severity threshold. Copilot Autofix suggestions require human review and are not a passing check.

Do not give untrusted PR jobs write permissions. Only the CodeQL, public OSV, and Scorecard jobs request the extra permissions needed for their service integration. Keep fork-token restrictions intact. Review every requested write scope before enabling it. Maintain a narrowly scoped exception for a check when its feature is unavailable rather than silently ignoring scan errors.
