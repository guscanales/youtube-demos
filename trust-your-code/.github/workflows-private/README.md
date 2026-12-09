# Private repository without GitHub Code Security

These files are documentation templates kept inside `trust-your-code/`. GitHub never runs workflows from this nested directory. Active public workflows live at the monorepo root in `.github/workflows/tyc-*.yml`. For a separate private teaching copy, adapt all paths and copy these templates to that copy's root `.github/workflows/`. Do not keep public CodeQL, dependency review, OSV SARIF, or Scorecard workflows active. This directory is inert until copied.

The jobs gate by scanner exit status. There is no CodeQL, dependency-review-action, SARIF upload, Security tab integration, or Scorecard Action. Native Dependabot alerts and update PRs remain free. TruffleHog replaces paid private secret scanning and push protection at the PR stage; add a local pre-push scan if you need a check before pushing. Semgrep CE replaces CodeQL's PR gate, with less semantic coverage. OSV and Trivy replace dependency review with full-tree vulnerability checks. Scorecard CLI can assess posture separately.

`osv.yml` calls the pinned scanner action directly because the upstream reusable PR workflow declares `security-events: write` internally even when SARIF upload is disabled. This private workflow scans the entire app and fails on existing as well as new vulnerabilities. It requires no GHAS and no SARIF permission.

SonarQube Cloud is optional and requires provisioning a project and `SONAR_TOKEN`, then setting `SONAR_ENABLED=true`. The supplied brief lists a private free limit of 50,000 LOC and 5 users. The 42Crunch manual workflow remains disabled; it requires a paid Platform token or trial. Use the free editor extension or web audit for the recording.

Private GitHub Free repositories have a monthly Actions minutes allowance; this many scanners on every update can exhaust it. Path filters, reduced schedules, and optional DAST help control usage. Do not require optional checks that skip on forks or unconfigured secrets. Required-check enforcement itself depends on the repository plan; confirm that rulesets or branch protection are available for your private copy.
