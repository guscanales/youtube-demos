# How to trust your code

A disposable demo for **“How to trust your code: a free security pipeline on every PR.”** A tiny Node notes API starts from a clean baseline. One patch introduces exactly seven grouped defects across application code, secrets, dependencies, container settings, Terraform, OpenAPI, and GitHub Actions.

[SCORECARD.md](SCORECARD.md) records measured local results. [RESEARCH.md](RESEARCH.md) is the supplied 2026-12-08 research snapshot, including pricing sources and integration details. Cloud jobs are prepared but have not run on GitHub. No repository has been published and no commits have been created.

## Run locally

Use Node 24 or newer with `node:sqlite`, Python 3.11, and macOS arm64 for the included scanner installer. Docker is unnecessary for local scans. Internet access is required for scanner installation, OSV queries, and Trivy databases. The API listens on loopback by default and stores two notes only in memory.

```sh
cd trust-your-code  # from the youtube-demos repository root
python3 scripts/install-local.py
node scripts/smoke-app.mjs
scripts/scan-local.sh clean-main
```

The installer uses official release binaries, checks captured SHA256 digests, and installs Semgrep CE and Checkov into `.tools/venv`. Nothing is installed globally. Python scanner versions are pinned; their transitive dependencies are resolved by pip. For other operating systems, install equivalent official scanner versions into `.tools/bin` and a local Python venv. The tested versions are listed in SCORECARD.md.

To start the API manually:

```sh
DEMO_TOKEN="$(openssl rand -hex 24)" node app/server.js
# Another terminal: curl http://127.0.0.1:8080/health
# /notes requires Authorization: Bearer <the token you chose>.
```

The smoke script checks health, authentication, search, query length, and whether an injection payload changes results. `npm ci --ignore-scripts --prefix app` is available if you want to install the lockfile; the API itself imports no npm packages. Minimist exists only to demonstrate a dependency downgrade.

## Apply the bad PR

```sh
scripts/apply-bad-pr.sh
node scripts/smoke-app.mjs --expect-bad
scripts/scan-local.sh bad-pr
```

The seven `PLANTED` comments identify grouped defects, not the number of alerts:

1. SQLite query assembled by concatenating request input.
2. A synthetic AWS access ID with `FAKEDEMONOTREALX` plus AWS's published example secret, detected without network verification. These are never-issued credentials.
3. Minimist downgraded from 1.2.8 to 0.0.8 in both manifest and generated lockfile.
4. Node 16 Alpine image plus a root runtime user.
5. Public S3 ACL, disabled public-access controls, and removed explicit encryption resource.
6. An OpenAPI contract with no authentication scheme and an unbounded query string.
7. A `pull_request_target` preview workflow with PR-head checkout, mutable action reference, and `write-all` permissions.

The preview workflow lands in `trust-your-code/.github/workflows/preview.yml`. GitHub only runs workflows at the monorepo root, so this nested fixture is inert and still scanned by Checkov. Its extra guards remain: its branch filter targets an unused branch and its job requires `workflow_dispatch`, which its trigger cannot produce. Preserve both guards. The old container cannot run this modern SQLite app. Terraform is an inspection fixture, never an instruction to deploy. Modern S3 provides default encryption even when explicit configuration is missing; the defect illustrates configuration policy, not proof that S3 stores unencrypted bytes.

This checkout has an **unborn `main`** and a staged clean baseline because the build request prohibited commits. Git cannot retain two real branches before a first commit. The application script changes symbolic HEAD to `feature/bad-pr`, retains the clean index, and applies the patch only to working files. Return to the staged clean baseline with:

```sh
git -C .. apply -R --directory=trust-your-code trust-your-code/pr/planted-bugs.patch
git symbolic-ref HEAD refs/heads/main
```

After you create your own initial commit, the script uses `git switch -c feature/bad-pr` and requires a clean working tree. Never commit while the synthetic bad PR is applied unless you intend to publish that teaching fixture.

## Public and private cost map

This table condenses section 5 of the supplied research brief. Limits and eligibility are a snapshot, so check the linked pricing references in RESEARCH.md before recording.

| Tool | Public free path | Private free path / limitation |
| --- | --- | --- |
| CodeQL and Copilot Autofix | Public code scanning and suggested fixes | Paid GitHub Code Security required |
| Copilot Code Review | Paid Copilot plan | Paid plan; metered usage |
| Dependabot | Alerts, updates, dependency review | Alerts and updates free; dependency-review-action requires paid security features |
| Native secret scanning / push protection | Free for public repos | Paid Secret Protection; use TruffleHog locally and in PRs |
| SonarQube Cloud | Eligible OSS projects | Brief lists 50k LOC and 5 users; provision token and project |
| SonarQube Community Build | Self-hosted | Free hosting software; no supported native PR decoration or branch analysis |
| Semgrep CE | Free CLI, unlimited | Free CLI, unlimited; single-file analysis. Hosted free platform has contributor/repo limits |
| Trivy, Checkov, OSV, ZAP | Free OSS | Free OSS, consume Actions minutes |
| Gitleaks CLI | Free MIT CLI | Free MIT CLI. Official Action has org license restrictions |
| TruffleHog | Free OSS | Free OSS; live verification is optional and disabled in this fixture |
| OpenSSF Scorecard | Public Action | Use CLI without GHAS; official Action is restricted |
| 42Crunch | Free editor/web audit | Same free editor/web path; CI action requires Platform token, paid or trial |
| Snyk | Public OSS free path | Brief lists monthly limits: 200 Open Source, 100 Code, 300 IaC, 100 Container tests |
| GitGuardian | Starter plan | Brief lists 25 developers, 10k calls/month, 50 requests/minute, PAT only |
| Fortify, Veracode | No permanent self-serve free scan verified | Commercial subscription or sales evaluation |

The public pipeline includes CodeQL v4, dependency review, the OSV reusable PR workflow, TruffleHog, Semgrep CE, Trivy filesystem and configuration scans, Checkov including `github_actions`, optional Sonar, ZAP baseline, optional paid 42Crunch, and Scorecard on main. Top-level permissions are `contents: read`; writes are limited to integration jobs. Every action reference is pinned to a full commit SHA, with a version comment. [docs/action-pins.json](docs/action-pins.json) contains actual `git ls-remote` tag results, including peeled annotated tags. An immutable SHA prevents tag substitution, but does not establish that its contents are trustworthy. Review upstream code and release advisories before updating.

The Semgrep job uses the transparent repository rule in `.semgrep.yml` for `node:sqlite`. It is a narrow teaching rule, not the complete Semgrep security ruleset. Supplement it with reviewed community rules in a real project. The Semgrep container tag and upstream scanners' image/download versions are separate from action commit pins; a production rollout should pin and review those artifacts too.

## Public monorepo setup

This demo lives in [youtube-demos](https://github.com/guscanales/youtube-demos),
with no commits or publication performed during migration. Review the clean staged
baseline before creating the initial commit and publishing the monorepo. Do not
create a separate repository for this demo. Tools and raw results stay ignored.
The MIT license supports an OSS demo; each scanner retains its own license.

Active workflows live in `../.github/workflows/tyc-*.yml`, with `TYC · ` names and
`trust-your-code/**` filters for PRs and pushes to main. `Repo · Scorecard` checks
the whole repository on main and its schedule. Dependabot and CODEOWNERS also live
in the root `../.github/`. CodeQL uses `../.github/tyc-codeql-config.yml`.
Root workflow edits should be verified locally with actionlint; demo path filters
mean a change only to root configuration does not trigger demo scans.

Enable Actions, Dependabot alerts and security updates, native secret scanning and push protection, and CodeQL/code scanning. Disable GitHub's default CodeQL setup if it conflicts with this advanced setup. Wait for the baseline jobs, inspect logs, then configure [branch protection](docs/branch-protection.md). CodeQL completion alone does not enforce an alert threshold; configure code scanning merge protection too.

For Sonar, create an eligible project, replace `sonar.organization` and `sonar.projectKey`, store `SONAR_TOKEN` as a repository secret, disable Sonar automatic analysis if using CI, and set repository variable `SONAR_ENABLED=true`. Fork PRs skip token-dependent analysis. Optional 42Crunch is gated on `CRUNCH_ENABLED` for filtered PR/push events or manual dispatch after provisioning `FX_API_TOKEN` and `CRUNCH_ENABLED=true`; free recording uses the VS Code extension or web audit.

After main has a baseline commit, apply the bad PR script, make your own feature commit, push that branch, and open a PR. Keep preview guards intact. Public push protection might block even a synthetic fixture; inspect its message and use GitHub's documented test-credential exception only if offered. Do not weaken protection globally. The patch file already contains synthetic credential text, so the initial push can also encounter this check.

GitHub's Ubuntu runners supply Docker for scanner actions and ZAP, even though this Mac has none. ZAP starts the app in the job and passively scans `/health`; it cannot prove the authenticated search route is safe or detect SQL injection through passive scanning. Add authenticated API DAST in a real app. Review and calibrate any baseline passive alerts before requiring ZAP.

## Make a private copy

The nested `.github/workflows-private/` files are documentation templates and never run in this monorepo. For a separate private teaching copy, adapt their paths and copy them to that copy's root `.github/workflows/`. Keep the root Dependabot configuration. Do not run the public CodeQL, dependency-review, Scorecard, or public OSV integration on a private repo without the necessary paid features. See the [private variant notes](.github/workflows-private/README.md) for the exit-code gates and what disappears. Private Actions minutes and availability of required-check enforcement depend on the account plan.

## Recording order

1. Show the clean API and `node scripts/smoke-app.mjs`, then the all-green local summary.
2. Explain the layers using the cost map. Show what public GitHub enables and what the private variant replaces.
3. Show pinned actions, minimal permissions, Dependabot, and the inert bad workflow's guards.
4. Apply the patch; inspect the seven comments and the vulnerable smoke result.
5. Run local scanners and use SCORECARD.md to show overlaps, actual misses, and policy exceptions.
6. In the monorepo teaching PR, verify CodeQL sink support and Sonar findings, OSV regression checks, dependency review, secret alerts, and the configured merge gate. Show Autofix only if GitHub offers it.
7. Open the OpenAPI file in the free 42Crunch extension/web audit. Show ZAP's limited passive coverage. Close with reviewing a fix, not accepting an AI patch blindly.

## Hardening checklist

- Pin action commits and review the code behind each SHA; let Dependabot propose updates.
- Use `contents: read` by default, scope writes per job, and disable checkout credential persistence.
- Run untrusted code under `pull_request`, never privileged `pull_request_target`.
- Require review of workflow and scanner configuration changes with an active CODEOWNERS entry.
- Use short-lived OIDC for real deployments, scoped to protected branches and environments.
- Lock dependencies and use `npm ci --ignore-scripts` where the application allows it.
- Protect main, require meaningful checks and security alert thresholds, and review AI fixes.
- Scope scans explicitly. The inert patch, `.tools/`, and raw results are excluded so fixture text and scanner caches do not contaminate baseline results. Applied files remain in scope.
- Keep policy exceptions visible: this undeployed demo skips S3 replication, access logging, event notifications, and customer-managed KMS requirements. It still checks public access and explicit encryption policy. See comments in `app/infra/main.tf`.

Scanner success is evidence about configured rules and available databases. Read the misses and cloud-verification limits in SCORECARD.md before presenting the pipeline as complete security coverage.
