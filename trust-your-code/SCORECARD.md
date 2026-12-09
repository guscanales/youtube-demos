# Measured security scorecard

Measured locally on 2026-12-09, macOS arm64, Node 26.13.1, Python 3.11.10. No Docker, GitHub repository, cloud scan, or deployment was used. These are working-tree scans with the inert patch directory and scanner downloads excluded. The bad-PR preview job cannot run because its event guard is incompatible with its trigger.

## Actual exit codes

| Command | Clean main | Bad PR | Interpretation |
| --- | ---: | ---: | --- |
| Semgrep CE 1.188.0 | 0 | 1 | One SQLite query rule match |
| Gitleaks 8.30.1 | 0 | 1 | One AWS access-token match, redacted report |
| TruffleHog 3.100.1 | 0 | 183 | One unverified AWS credential pair; verification disabled |
| Trivy fs 0.77.0 | 0 | 1 | Two minimist CVEs and synthetic AWS ID |
| Trivy config 0.77.0 | 0 | 1 | Root runtime and S3 policy findings |
| OSV-Scanner 2.7.1 | 0 | 1 | Two minimist advisories |
| Checkov 3.4.14 | 0 | 1 | Ten failures across Terraform, Dockerfile, workflows, OpenAPI |
| actionlint 1.7.12 | 0 | 0 | Both pipelines are syntactically valid; this is not a workflow security scanner |

Raw logs and JSON are in `results/raw/clean-main/` and `results/raw/bad-pr/`, including `summary.tsv`. Tool downloads and verified installation logs are in `.tools/` and `results/raw/verified-install.log`. Raw artifacts are deliberately ignored by Git; preserve or export them separately if sharing this recording's evidence. Findings below were read from those logs, not inferred from nonzero exit codes. No final scanner failed due to infrastructure errors.

## Seven planted defects versus local tools

“None” means no finding from the configured run, including tools for which the defect is outside their scope. “Partial” means the group contains a component the tool missed. Trivy columns distinguish filesystem scanning from configuration scanning.

| Planted defect | Semgrep CE | Gitleaks | TruffleHog | Trivy fs | Trivy config | OSV | Checkov | actionlint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Concatenated SQLite query | Caught: repository rule | None | None | None | None | None | None | None |
| 2. Synthetic provider credential | None | Caught: aws-access-token | Caught: AWS, unverified | Caught: aws-access-key-id | None | None | None | None |
| 3. Minimist 0.0.8 | None | None | None | Caught: two CVEs | None | Caught: two advisories | None | None |
| 4. Old base plus root runtime | None | None | None | None | Partial: DS-0002 root | None | Partial: CKV_DOCKER_8 root | None |
| 5. Public S3 plus removed encryption config | None | None | None | None | Caught: public access and encryption policy | None | Partial: six public-access failures | None |
| 6. Missing OpenAPI security plus unbounded query | None | None | None | None | None | None | Partial: two authentication checks | None |
| 7. Privileged PR workflow and mutable action | None | None | None | None | None | None | Partial: CKV2_GHA_1 write-all | None |

Every grouped defect has at least one measured local detection. This does not mean every component of every group was caught.

## Evidence and gaps

1. Semgrep reports `node-sqlite-concatenated-query` at `app/server.js:28`. This is a small, explicit repository rule matching concatenated SQLite query arguments, not evidence that an upstream community rule understands every `node:sqlite` sink. The smoke script separately proves that a query payload returns both in-memory notes in the bad version while returning no notes on main. Authentication and the input length bound still apply.
2. Gitleaks' standard rule and TruffleHog's standard AWS detector match `app/demo-credentials.env`. The literal AWS documentation access ID ending `EXAMPLE` is filtered by Gitleaks and TruffleHog's normal output settings. The fixture therefore uses a synthetic format-valid ID containing `FAKEDEMONOTREALX` with AWS's documented example secret. No AWS API verification was attempted. TruffleHog's decoded account metadata is a format-derived value, not evidence of a valid account or credential. No custom secret rule was needed.
3. OSV returns `GHSA-vh95-rmgr-6w4m` / `CVE-2020-7598` and `GHSA-xvch-5gv4-984h` / `CVE-2021-44906`. Trivy reports the same CVEs. The vulnerable package is never installed or imported by this demo. The clean lockfile contains minimist 1.2.8, allowing OSV to distinguish a clean scan from its “no package sources” error.
4. Trivy `DS-0002` and Checkov `CKV_DOCKER_8` catch `USER root`. Neither measured configuration run flags the Node 16 base tag. A filesystem scan does not inspect OS packages inside an unbuilt image. Image scanning was not run because Docker is unavailable. The old image also cannot execute `node:sqlite`; the fixture is for static inspection only.
5. Trivy reports `AWS-0086`, `AWS-0087`, `AWS-0091`, `AWS-0092`, `AWS-0093`, and `AWS-0132`. Checkov reports `CKV_AWS_53`, `54`, `55`, `56`, `20`, and `CKV2_AWS_6`. Checkov does not separately report missing explicit encryption in this run. Modern S3 encrypts new uploads by default; absence of an encryption resource is a policy signal, not proof of plaintext storage.
6. Checkov reports `CKV_OPENAPI_4` and `CKV_OPENAPI_5`. It does not flag removal of `maxLength`. The runtime still requires a bearer token and limits query length; the planted issue is the weakened API contract. A specialized API audit is needed to evaluate the unbounded schema part.
7. Checkov reports `CKV2_GHA_1` for top-level `write-all`. It does not separately flag PR-head checkout under `pull_request_target` or the unpinned `actions/github-script@v8` in this run. actionlint returns 0 because the fixture is valid YAML and uses valid GitHub Actions syntax. An unsafe workflow can pass syntax linting. Scorecard and dedicated workflow security rules can add coverage.

The baseline has documented policy exceptions: Checkov skips S3 replication, customer-managed KMS, access logging, and event notifications on the undeployed fixture. Trivy skips S3 access logging and the customer-managed-KMS preference where explicit SSE-S3 encryption is configured. No public-access, root-user, workflow-permission, or API-authentication check is suppressed. Read these as a green baseline under a stated policy, not universal compliance.

## Cloud-only expectations, not measured results

| Tool | Status | What to verify and why |
| --- | --- | --- |
| CodeQL v4 | Expected, verify on GitHub | SQL injection is the intended finding, but this exact `node:sqlite` sink might lack a model. The `security-extended` suite must be checked on the actual PR; analysis success is not proof of detection. This job analyzes JavaScript; it does not enable the separate GitHub Actions language suite. |
| SonarQube Cloud | Expected, verify on GitHub | Query construction and IaC/secret checks are intended targets. Exact SQLite sink support, rule activation, Quality Gate configuration, and the account tier determine actual coverage. `SONAR_TOKEN` and project placeholders must be configured first. |
| ZAP baseline | Expected, verify on GitHub | Passive findings describe the running `/health` endpoint and response headers. It is not expected to catch SQL injection, the dependency downgrade, Terraform, or workflow defects. It does not authenticate to `/notes`. No local ZAP run occurred without Docker. |
| 42Crunch API audit | Expected, verify on GitHub for paid CI; verify in free editor/web audit | Missing security and unbounded query schemas are intended audit findings. The free recording path uses the extension/web tool. The optional manual action needs a Platform token and is disabled by default. No audit score was fabricated. |
| Copilot Autofix | Expected, verify on GitHub | May suggest a fix only if CodeQL produces a supported alert. It is remediation assistance, not another scanner. No offered fix or correctness is guaranteed; rerun tests and scanners after reviewing it. |

Public dependency review, OSV's reusable PR comparison, native secret scanning, and Scorecard are also unexecuted GitHub integrations. Dependency review and OSV should detect the introduced minimist advisories. Native secret scanning may suppress test credentials or block a fixture push. Scorecard analyzes default-branch posture, so it will not necessarily report a new defect on an unmerged PR; do not merge the bad fixture to force a score. Check logs and actual alert behavior before recording a successful claim.

## Monorepo verification (2026-12-09)

The demo now lives in `trust-your-code/` in `guscanales/youtube-demos`.
Active workflows are root `.github/workflows/tyc-*.yml`, with `TYC · ` names,
explicit demo scan paths, and PR/push path filters. `Repo · Scorecard` retains
repository scope. Private templates stay nested as documentation. GitHub cloud
jobs have not run.

The migrated clean tree passed all eight local checks: Semgrep, Gitleaks,
TruffleHog, Trivy filesystem, Trivy configuration, OSV, Checkov, and actionlint.
Root actionlint also passed separately. A temporary monorepo copy applied
`pr/planted-bugs.patch` through the updated script without commits. All seven
grouped defects retained the detections listed above: SQLite concatenation,
synthetic credentials, minimist advisories, root container user, S3 policies,
OpenAPI authentication, and the nested preview workflow's write-all permission.
Checkov still reported ten failures; actionlint passed the valid but unsafe YAML.
The temporary copy was removed; the original fixture stayed clean on main.
Ignored evidence is in `results/raw/monorepo-clean/` and
`results/raw/monorepo-bad/`. PQC `npm run verify` also reported zero unexpected
failures. No commit, push, GitHub repository creation, or cloud scan occurred.
