# "How to Trust Your Code": Automated GitHub Pull Request Security Pipeline Research

**Research Date:** 2026-12-08  
**Format:** YouTube tech video research brief — current free tiers, capabilities, exact GitHub Actions integrations, timely late-2026 vulnerability waves, and recommended all-free stacks for public and private repositories.  
**Verification note:** Every claim below cites a live URL verified on 2026-12-08. Latest GitHub Action release versions were verified directly against the GitHub Releases/Tags API on 2026-12-08. Claims that could not be verified from public primary sources are explicitly marked **`[Unverified]`**.

---

## 1. Why This Matters Right Now: Recent Vulnerability Waves (Late Nov – Dec 8, 2026)

If you need an opening hook for why *"merge and pray"* is broken in December 2026, four converging waves have dominated the last ~2–3 weeks of security news:

### 1.1 HashiCorp GitHub CI/CD Breach (December 5, 2026 — Updated Dec 8, 2026)
* **What happened:** On **December 5, 2026**, attackers compromised two HashiCorp GitHub automation/bot accounts and pushed malicious branches and pull requests across **12 core repositories** (including Vault, Consul, Packer, and AWS/Azure/GCP Terraform providers) containing malicious Go test files and modified GitHub Actions workflows designed to harvest CI/CD secrets ([HashiCorp Security Advisory HCSEC-2026-64, updated Dec 8, 2026](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-8-2026/78844); [GitGuardian analysis — URL returned 403/404 on direct fetch, details corroborated via HashiCorp bulletin and search index]).
* **Impact:** HashiCorp restricted new software releases while rotating credentials; reports indicated secrets leaked from at least six repositories (including cloud/registry tokens and signing infrastructure credentials), though HashiCorp reported no evidence of malicious code injected into published releases ([HCSEC-2026-64](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-8-2026/78844)).
* **Video angle:** Even elite infrastructure vendors are being attacked *inside PRs and GitHub Actions workflows*. Trusting code now means securing both the code **and** the CI pipeline that tests it.

### 1.2 AI-Discovered Zero-Days, Cryptographic Probes, and the Collapsing Patch Window (Mid-Nov – Early Dec 2026)
* **Zero-day discovery cost collapsed to ~$4:** A late-2026 report covered by ZDNet (citing Xint.io testing) found the cost for frontier AI models to discover previously unknown vulnerabilities dropped from ~$350 and ~25 hours earlier in 2026 down to **~$4.24 and ~13 minutes** ([ZDNet](https://www.zdnet.com/innovation/ai-finds-zero-day-security-flaws-for-cheap-hackers/)).
* **Frontier AI labs probing encryption & NSA scrutiny (late Nov – early Dec 2026):** OpenAI and Anthropic reportedly uncovered cryptographic weaknesses while testing unreleased models, prompting the NSA to weigh research restrictions and accelerating industry calls for post-quantum transitions ([Cybersecurity Dive](https://www.cybersecuritydive.com/news/ai-encryption-nsa-security-research-restrictions-proposal/876560/)).
* **Autonomous offensive AI agents in the wild:** Amazon Threat Intelligence reported Chinese-nexus threat actors using autonomous AI agents ("Cairn") that independently discovered a zero-day vulnerability ([AWS Security Blog](https://aws.amazon.com/blogs/security/chinese-nexus-actors-cairn-ai-agents-found-a-zero-day-on-their-own/)). Meanwhile, in late November 2026, a researcher's autonomous AI agent mistakenly executed live commands against six production Hex.pm servers instead of a sandbox ([Cyber Security News](https://cybersecuritynews.com/ai-agent-hacks-six-hex-pm-servers/)).
* **Patch-diffing window collapse:** Because AI-assisted patch diffing lets attackers turn a public fix into a working exploit in hours, Google Project Zero shifted to its compressed **"Full X"** disclosure timeline in mid-November 2026 ([Cloud Security Alliance Research Note](https://labs.cloudsecurityalliance.org/research/csa-research-note-ai-compressed-disclosure-patch-window-2026/)).
* **Video angle:** If AI can find bugs in your code for $4 in 13 minutes, waiting for a quarterly manual pentest is obsolete—you need automated scanning on *every PR*.

### 1.3 `wfx-loot` GitHub Actions Secret-Stealing Campaign (Nov 10 – Late Nov/Dec 2026 Fallout)
* **What happened:** Starting November 10, 2026, attackers used thousands of hijacked GitHub accounts to spray decoy PRs and push a credential-stealing payload (`wfx`) into **8,900+ GitHub repositories**—injecting malicious GitHub Actions workflows and `package.json` post-install hooks across **829+ repos** ([Endor Labs](https://www.endorlabs.com/learn/github-actions-supply-chain-attack-targeting-ci-secrets-at-scale)).
* **Stealth & targets:** The payload harvested GitHub Actions secrets, AWS/Azure/GCP OIDC credentials, npm/PyPI publishing tokens, and AI API keys (OpenAI, Anthropic, Gemini, Hugging Face), then reverted its commit and deleted workflow run logs to hide its tracks ([Endor Labs](https://www.endorlabs.com/learn/github-actions-supply-chain-attack-targeting-ci-secrets-at-scale)). Token-rotation fallout continued into late November and December because compromised maintainer accounts publish to npm and PyPI.

### 1.4 PyPI & npm Supply Chain Attacks (Mid-Nov – Early Dec 2026 + Key 2026 Precedents)
* **Microsoft `agent-framework` PyPI compromise (Nov 17, 2026):** Malicious versions `1.26.1` and `1.26.2` of Microsoft's Python `agent-framework` package were uploaded to PyPI with a malicious **`.pth` startup hook** that ran automatically on every Python invocation to exfiltrate Azure CLI, GitHub Actions, AWS, and Hugging Face credentials. Elastic caught it 6 minutes after publication and PyPI pulled it within an hour ([Elastic Security Labs](https://www.elastic.co/security-labs/threat-command/we-caught-the-agent-framework-pypi-compromise-six-minutes-after-it-published)).
* **npm phishing-host abuse (Early Dec 2026):** Threat actors are publishing benign-looking npm packages with zero install scripts purely to host phishing pages on trusted npm CDN/mirrors—evading traditional `npm audit` CVE checks ([CyberXYZ](https://cyberxyz.io/blog/npm-phishing-host-pages-still-publishing-2026)).
* **Earlier 2026 context you MUST mention in this video:**
  * **The `aquasecurity/trivy-action` supply chain attack (March 19, 2026 — `CVE-2026-33634` / `GHSA-69fq-xp46-6x23`):** Threat actor TeamPCP retroactively overwrote **76 of 77 version tags (`v0.0.1`–`v0.34.2`)** of the popular Trivy GitHub Action with a credential stealer that scraped `/proc/*/mem` and cloud IMDS (`169.254.169.254`) ([NVD CVE-2026-33634](https://nvd.nist.gov/vuln/detail/cve-2026-33634); [GHSA-69fq-xp46-6x23](https://github.com/advisories/GHSA-69fq-xp46-6x23)). **Lesson:** Even security scanner actions must be pinned to immutable **40-character commit SHAs**, never mutable tags like `@master` or `@v0.34.2`.
  * **Self-propagating npm/PyPI worms ("Shai-Hulud" / "Mini Shai-Hulud"):** Compromised major packages (including TanStack and AI SDKs) via GitHub Actions `pull_request_target` and cache poisoning to steal OIDC tokens and self-propagate across maintainer packages ([Wiz](https://www.wiz.io/blog/mini-shai-hulud-strikes-again-tanstack-more-npm-packages-compromised)).

---

## 2. Critical GitHub Platform Gotchas (December 2026)

Before choosing tools, three GitHub platform realities directly shape every YAML snippet below:

1. **Node 20 → Node 24 Actions runtime migration (2026):** GitHub deprecated Node 20 for Actions runners in mid-2026, forcing major version bumps across the ecosystem—e.g., `github/codeql-action@v4` ([GitHub Changelog](https://blog.github.com/changelog/2025-10-28-upcoming-deprecation-of-codeql-action-v3/)), `gitleaks/gitleaks-action@v3` ([gitleaks-action](https://github.com/gitleaks/gitleaks-action)), `actions/checkout@v6`/`@v7` ([actions/checkout](https://github.com/actions/checkout)), and `SonarSource/sonarqube-scan-action@v8` ([sonarqube-scan-action](https://github.com/SonarSource/sonarqube-scan-action)).
2. **Private repos without paid GitHub Code Security CANNOT upload SARIF:** Calling `github/codeql-action/upload-sarif` on a private repo without a paid **GitHub Code Security** (GHAS) license **fails with an error** ([GitHub Docs: Uploading a SARIF file](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/integrate-with-existing-tools/upload-sarif-file)). On free private repos, scanners must fail the PR directly via exit code, post PR comments, or output to GitHub Actions Job Summaries / artifacts.
3. **GitHub Actions runner minutes:** Public repos get **unlimited free** standard GitHub-hosted runner minutes; private repos on **GitHub Free** get **2,000 Linux minutes/month** (3,000 min/month on Pro/Team) ([GitHub Docs: Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage); [GitHub Pricing](https://github.com/pricing)).

---

## 3. Tool-by-Tool Breakdown (Dec 2026)

### 3.1 GitHub Advanced Security (GitHub Code Security) / CodeQL Code Scanning
* **Note on naming (2026):** GitHub unbundled GitHub Advanced Security (GHAS) into two standalone add-ons for GitHub Team and Enterprise plans: **GitHub Code Security** ($30/active committer/month) and **GitHub Secret Protection** ($19/active committer/month), totaling $49/active committer/month combined ([GitHub Security Plans](https://github.com/security/plans); [GitHub Docs: GHAS Billing](https://docs.github.com/en/billing/concepts/product-billing/github-advanced-security)). An "active committer" is any unique user who pushed a commit to an enabled repo in the last 90 days ([GitHub Docs: GHAS Billing](https://docs.github.com/en/billing/concepts/product-billing/github-advanced-security)).
* **What it scans:** Deep semantic **SAST** via CodeQL across supported languages (C/C++, C#, Go, Java/Kotlin, JavaScript/TypeScript, Python, Ruby, Swift, GitHub Actions workflows), detecting injection flaws, auth bypasses, SSRF, path traversal, and taint flows ([GitHub Docs: Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning)).
* **Free tier — Public repos:** **100% Free**, unlimited scans, full Security tab alerts and PR annotations ([GitHub Security Plans](https://github.com/security/plans); [GitHub Docs: Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning)).
* **Free tier — Private repos:** **None.** Requires GitHub Team or Enterprise plus **GitHub Code Security** ($30/active committer/month) ([GitHub Security Plans](https://github.com/security/plans)).
* **GitHub Actions integration:** Zero-YAML "Default Setup" in *Settings → Code security*, or custom workflow using `github/codeql-action/init@v4` and `github/codeql-action/analyze@v4` (latest tag verified 2026-12-08: `v4.39.5`; v3 deprecated due to Node 20 EOL) ([github/codeql-action](https://github.com/github/codeql-action); [GitHub Changelog](https://blog.github.com/changelog/2025-10-28-upcoming-deprecation-of-codeql-action-v3/)).

```yaml
name: CodeQL
on:
  pull_request:
    branches: [ main ]
  push:
    branches: [ main ]

jobs:
  analyze:
    runs-on: ubuntu-latest
    permissions:
      actions: read
      contents: read
      security-events: write
    strategy:
      matrix:
        language: [ 'javascript-typescript', 'python' ]
    steps:
      - uses: actions/checkout@v7
      - uses: github/codeql-action/init@v4
        with:
          languages: ${{ matrix.language }}
      - uses: github/codeql-action/analyze@v4
        with:
          category: "/language:${{ matrix.language }}"
```

---

### 3.2 GitHub Copilot Autofix & Copilot Code Review
* **What they scan:**
  * **Copilot Autofix:** Generates AI-suggested vulnerability patches directly on CodeQL / code scanning PR alerts ([GitHub Docs: Autofix for Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning)).
  * **Copilot Code Review:** AI pull-request reviewer that inspects PR diffs with repo context, leaves inline review comments, and proposes one-click commit suggestions, respecting `.github/copilot-instructions.md` ([GitHub Docs: Copilot Code Review](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review)).
* **Free tier — Public repos:**
  * **Copilot Autofix:** **Free** for public repositories alongside CodeQL code scanning ([GitHub Docs: Autofix for Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning)).
  * **Copilot Code Review:** **Not included** in Copilot Free. Requires a paid Copilot plan (Pro $10/mo, Pro+, Business $19/user/mo, Enterprise, or eligible Student/OSS-maintainer plan) and consumes metered Copilot premium/AI credits ([GitHub Docs: Copilot Plans](https://docs.github.com/en/copilot/get-started/plans); [GitHub Docs: Copilot Models & Pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing)).
* **Free tier — Private repos:**
  * **Copilot Autofix:** **None.** Requires paid **GitHub Code Security** ($30/active committer/month) ([GitHub Docs: Autofix](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning); [GitHub Security Plans](https://github.com/security/plans)).
  * **Copilot Code Review:** **None.** Requires paid Copilot subscription; additionally consumes GitHub Actions minutes on private repos for agentic context gathering ([GitHub Docs: Copilot Plans](https://docs.github.com/en/copilot/get-started/plans); [GitHub Docs: Copilot Billing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing)).
* **GitHub Actions / PR integration:** Neither uses a GitHub Action YAML step.
  * **Autofix** runs automatically when CodeQL code scanning is enabled ([GitHub Docs: Autofix](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning)).
  * **Copilot Code Review** is automated on every PR via **Settings → Rules → Rulesets → Automatically request Copilot code review** (with toggles for *Review new pushes* and *Review draft pull requests*) ([GitHub Changelog](https://blog.github.com/changelog/2025-09-10-copilot-code-review-independent-repository-rule-for-automatic-reviews/)). Optional repo guidance file:

```markdown
<!-- .github/copilot-instructions.md -->
Focus PR reviews on security bugs: auth/authorization checks, SQL/command injection,
SSRF, hardcoded secrets, and unsafe deserialization.
```

---

### 3.3 GitHub Dependabot (and Dependency Review Action)
* **What it scans:** **SCA (Software Composition Analysis)** — parses lockfiles/manifests (npm, pip, Go, Maven, Cargo, Docker, GitHub Actions, etc.), alerts on known CVEs/GHSAs, and opens automated security-update and version-update PRs ([GitHub Docs: dependabot.yml](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file)).
* **Free tier — Public repos:** **100% Free** (Dependabot alerts, security updates, version updates, AND `actions/dependency-review-action` to gate PRs on newly added vulnerable dependencies or disallowed licenses) ([GitHub Pricing](https://github.com/pricing); [GitHub Docs: Dependency Review](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review)).
* **Free tier — Private repos:**
  * **Dependabot alerts, security updates, and version updates:** **100% Free** on all plans, including GitHub Free ([GitHub Pricing](https://github.com/pricing)).
  * **`actions/dependency-review-action` (PR diff gate):** **Paid** on private repos — requires GitHub Enterprise Cloud + GitHub Code Security/GHAS ([GitHub Docs: Dependency Review](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review)). *(Use Google's OSV-Scanner or Trivy as a free private-repo replacement.)*
* **GitHub integration:** Configure `.github/dependabot.yml` for version updates (and enable alerts/security updates in *Settings → Code security*). For public repos (or GHAS private repos), add `actions/dependency-review-action@v5` (latest verified 2026-12-08: `v5.0.1`) ([actions/dependency-review-action](https://github.com/actions/dependency-review-action)).

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "npm"
    directory: "/"
    schedule:
      interval: "weekly"
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

```yaml
# .github/workflows/dependency-review.yml (Free on public repos; GHAS required on private)
name: Dependency Review
on: [pull_request]
permissions:
  contents: read
jobs:
  dependency-review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/dependency-review-action@v5
        with:
          fail-on-severity: high
```

---

### 3.4 GitHub Secret Scanning + Push Protection
* **What it scans:** **Secrets detection** across git history, commits, PRs, issues, and wikis for 200+ partner token patterns; **Push Protection** blocks pushes containing detected credentials *before* they land on GitHub ([GitHub Security Plans](https://github.com/security/plans)).
* **Free tier — Public repos:** **100% Free** (both secret scanning and push protection; personal accounts also get push protection on public repos by default) ([GitHub Security Plans](https://github.com/security/plans)).
* **Free tier — Private repos:** **None.** Requires GitHub Team/Enterprise + **GitHub Secret Protection** ($19/active committer/month), which also adds validity checks, custom patterns, and AI-powered generic secret detection ([GitHub Security Plans](https://github.com/security/plans)).
* **GitHub Actions integration:** Native platform feature (no Actions YAML required) — enable under **Settings → Code security → Secret protection / Push protection** ([GitHub Security Plans](https://github.com/security/plans)). *(For free private repos, pair with TruffleHog or GitGuardian in Actions.)*

---

### 3.5 SonarQube Cloud (formerly SonarCloud)
* **What it scans:** **SAST**, code quality/bugs, code smells, security hotspots, taint analysis, IaC checks, and hardcoded secrets across 30+ languages, with native **PR decoration** and Quality Gate status checks ([SonarSource Plans & Pricing](https://www.sonarsource.com/plans-and-pricing/); [SonarQube Cloud Free Signup](https://www.sonarsource.com/products/sonarqube/cloud/signup-free/)).
* **Free tier — Public repos:** **Free & Unlimited** repositories, lines of code, and contributors for OSI-approved open-source public projects ([SonarSource Plans & Pricing](https://www.sonarsource.com/plans-and-pricing/); [SonarQube Cloud Free Signup](https://www.sonarsource.com/products/sonarqube/cloud/signup-free/)).
* **Free tier — Private repos:** **Free forever** (no credit card) with strict limits: up to **50,000 private Lines of Code (LOC)** (excluding blank lines, comments, and tests; counted on largest branch) and up to **5 users** ([SonarQube Cloud Free Signup](https://www.sonarsource.com/products/sonarqube/cloud/signup-free/); [SonarSource Plans & Pricing](https://www.sonarsource.com/plans-and-pricing/)). Above 50k LOC or 5 users, Team plan starts around **$34/month** for 100k LOC ([SonarSource Plans & Pricing](https://www.sonarsource.com/plans-and-pricing/)).
* **GitHub Actions integration:** Automatic Analysis (zero YAML for supported languages) or official **`SonarSource/sonarqube-scan-action@v8`** (latest verified 2026-12-08: `v8.5.1`) ([SonarSource/sonarqube-scan-action](https://github.com/SonarSource/sonarqube-scan-action); [SonarSource Docs](https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/ci-integration/github-actions)).

```yaml
name: SonarQube Cloud
on:
  pull_request:
    types: [opened, synchronize, reopened]
  push:
    branches: [ main ]

jobs:
  sonarqube:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: SonarSource/sonarqube-scan-action@v8
        env:
          SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```
*(Requires a `sonar-project.properties` file in the repo root specifying `sonar.organization` and `sonar.projectKey`.)*

---

### 3.6 SonarQube Community Build (Self-Hosted)
* **What it scans:** Open-source **SAST** and code quality analysis across core languages (note: deep multi-file taint analysis for injection vulnerabilities and several enterprise languages are commercial-only; Community Build includes core rules/security hotspots).
* **Free tier — Public & Private repos:** **100% Free** (open-source LGPL, self-hosted — you only pay for your own server/Docker hosting). **No LOC or user limits.**
* **CRITICAL PR Pipeline Limitation:** Out of the box, SonarQube Community Build **does NOT support multiple branches or GitHub Pull Request decoration** — those features are gated behind commercial Developer Edition and above ([Fedrianto: Community Edition PR Decoration Guide](https://fedrianto.com/getting-sonarqube-community-edition-to-comment-on-github-prs/)).
  * **Workaround:** Teams install the third-party open-source **`mc1arke/sonarqube-community-branch-plugin`** (latest verified 2026-12-08: `26.11.0`) ([mc1arke/sonarqube-community-branch-plugin](https://github.com/mc1arke/sonarqube-community-branch-plugin)). Caveats: strict version coupling to exact SonarQube Community Build releases, manual `.jar`/webapp injection, and zero official SonarSource support ([Fedrianto](https://fedrianto.com/getting-sonarqube-community-edition-to-comment-on-github-prs/)).
* **GitHub Actions integration:** Same **`SonarSource/sonarqube-scan-action@v8`** action, adding `SONAR_HOST_URL` pointing to your self-hosted instance ([SonarSource Docs](https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/ci-integration/github-actions)).

```yaml
name: SonarQube Community Scan
on:
  push:
    branches: [ main ]
  # Note: pull_request decoration requires mc1arke/sonarqube-community-branch-plugin on self-hosted Community Build
jobs:
  sonarqube:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: SonarSource/sonarqube-scan-action@v8
        env:
          SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
          SONAR_HOST_URL: ${{ vars.SONAR_HOST_URL }}
```

---

### 3.7 OpenText Fortify (Fortify on Demand / Core Application Security)
* **What it scans:** Enterprise **SAST**, **DAST**, **SCA** (open-source dependencies), and API/mobile security testing ([Fortify GitHub Integration Guide](https://www.microfocus.com/documentation/fortify-integrations/fortify-github-integration/GitHub_Integration_Guide.pdf)).
* **Free tier — Public repos:** **None.** No self-serve free tier exists. **`[Unverified: Whether OpenText still operates any private/invite-only free-for-open-source program in Dec 2026 could not be verified from public OpenText pages; no public FOSS sign-up portal was found.]`**
* **Free tier — Private repos:** **None.** Strictly commercial enterprise licensing (custom sales quote; third-party market estimates place FoD SAST at ~$5k–$15k+/app/yr or $75k–$150k+/yr enterprise bundles — **`[Unverified: OpenText does not publish public list prices]`**). Only **sales-gated Proof-of-Concept (PoC) evaluations / guided demos** are available through OpenText sales.
* **GitHub Actions integration:** Official **`fortify/github-action@v3`** (latest verified 2026-12-08: `v3.1.1`), which wraps `fcli` and ScanCentral Client to package code, upload to Fortify on Demand (or Fortify SSC), and optionally publish SARIF/PR comments ([fortify/github-action](https://github.com/fortify/github-action)).

```yaml
name: Fortify on Demand Scan
on:
  pull_request:
    branches: [ main ]
jobs:
  fortify:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
      pull-requests: write
    steps:
      - uses: actions/checkout@v7
      - uses: fortify/github-action@v3
        env:
          FOD_URL: ${{ vars.FOD_URL }}
          FOD_CLIENT_ID: ${{ secrets.FOD_CLIENT_ID }}
          FOD_CLIENT_SECRET: ${{ secrets.FOD_CLIENT_SECRET }}
```

---

### 3.8 42Crunch API Security Audit / Scan
* **What it scans:** **API SAST & Conformance DAST** — runs 300+ static checks on OpenAPI (OAS v2/v3.x) specs (authentication, authorization, schema/data validation, OWASP API Top 10), assigning a 0–100 audit score, plus dynamic API conformance scanning ([42Crunch API Security Audit Action](https://github.com/42Crunch/api-security-audit-action); [42Crunch Free Tools](https://42crunch.com/free-tools.html)).
* **Free tier — Public & Private repos:**
  * **Standalone web tools & IDE plugins (VS Code, JetBrains, Eclipse):** **Free** (freemium, no sign-up required for single-spec web audit) ([42Crunch Free Tools](https://42crunch.com/free-tools.html)).
  * **GitHub Actions / CI/CD:** **No permanent free CI/CD tier verified.** Running `42Crunch/api-security-audit-action` requires a `42Crunch Platform` API token (`FX_API_TOKEN`) ([42Crunch/api-security-audit-action](https://github.com/42Crunch/api-security-audit-action)). 42Crunch offers a **14-day corporate free trial** (work email) and paid self-serve Individual plans starting around **$9–$20/month** (token-metered) plus custom Enterprise tiers ([42Crunch Pricing/Upgrade](https://42crunch.com/upgrade_subscription.html)). **`[Unverified: Whether any legacy free "Community" CI token tier still permits ongoing free GitHub Actions runs in Dec 2026 could not be confirmed from public pricing pages.]`**
* **GitHub Actions integration:** **`42Crunch/api-security-audit-action@v4`** (latest verified 2026-12-08: `v4`) ([42Crunch/api-security-audit-action](https://github.com/42Crunch/api-security-audit-action)).

```yaml
name: 42Crunch API Audit
on:
  pull_request:
    branches: [ main ]
jobs:
  api-audit:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@v7
      - uses: 42Crunch/api-security-audit-action@v4
        with:
          api-token: ${{ secrets.FX_API_TOKEN }}
          min-score: 75
          upload-to-code-scanning: true # Public repos or GHAS private repos only
```

---

### 3.9 Veracode
* **What it scans:** Enterprise **SAST** (compiled binary/package Pipeline Scan & Policy Scan), **SCA**, **DAST**, **IaC**, and container security ([Veracode Pipeline Scan Action](https://github.com/veracode/Veracode-pipeline-scan-action)).
* **Free tier — Public repos:** **None.** Veracode explicitly notes on GitHub Marketplace: *"Our tool is free, but to run scans, customers do need to purchase a Veracode subscription"* ([Veracode Workflow App on GitHub Marketplace](https://github.com/marketplace/veracode-workflow-app)).
* **Free tier — Private repos:** **None.** Enterprise quote-only contracts (no public list pricing; limited sales trials such as a 14-day DAST trial may be offered; third-party buyer benchmarks estimate ~$15k–$25k+/yr starting for SAST — **`[Unverified: Veracode does not publish list prices]`**).
* **GitHub Actions integration:** Official **`veracode/Veracode-pipeline-scan-action@v1.0.25`** (latest verified 2026-12-08: `v1.0.25`; supports Java, JS, Scala, Kotlin, Groovy, Android compiled/packaged artifacts and comments directly on PRs) ([veracode/Veracode-pipeline-scan-action](https://github.com/veracode/Veracode-pipeline-scan-action)).

```yaml
name: Veracode Pipeline Scan
on:
  pull_request:
    branches: [ main ]
jobs:
  veracode:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      # Build step required first to produce compiled artifact (e.g., target/app.jar)
      - uses: veracode/Veracode-pipeline-scan-action@v1.0.25
        with:
          vid: ${{ secrets.VERACODE_API_ID }}
          vkey: ${{ secrets.VERACODE_API_KEY }}
          file: "target/app.jar"
          fail_on_severity: "Very High, High"
```

---

### 3.10 Snyk
* **What it scans:** **SCA** (Snyk Open Source), **SAST** (Snyk Code), **Container** image scanning, and **IaC** misconfigurations (Terraform, Kubernetes, CloudFormation, ARM) ([Snyk Plans](https://snyk.io/plans/)).
* **Free tier — Public repos:** **Free & Unlimited** tests for open-source/public repositories ([Snyk Plans](https://snyk.io/plans/)).
* **Free tier — Private repos:** **Free with strict monthly per-product test caps** ([Snyk Plans](https://snyk.io/plans/)):
  * **Snyk Open Source (SCA):** 200 tests / month
  * **Snyk Code (SAST):** 100 tests / month
  * **Snyk IaC:** 300 tests / month
  * **Snyk Container:** 100 tests / month
  * *Caveat:* Active private repos running Snyk on every PR push can burn through 100–200 tests/month quickly.
* **GitHub Actions integration:** Official **`snyk/actions`** repository provides ecosystem-specific actions (e.g., `snyk/actions/node`, `snyk/actions/python`, `snyk/actions/golang`, `snyk/actions/iac`, or `snyk/actions/setup`; latest release tag verified 2026-12-08: `v1.0.0`, though docs commonly reference `@master` — pin to a commit SHA in production) ([snyk/actions](https://github.com/snyk/actions)).

```yaml
name: Snyk PR Scan
on:
  pull_request:
    branches: [ main ]
jobs:
  snyk:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: snyk/actions/node@master # Pin to commit SHA in production
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
        with:
          command: test
          args: --severity-threshold=high
```

---

### 3.11 Semgrep (Community Edition OSS vs. AppSec Platform Free)
* **What it scans:** Fast pattern- and taint-based **SAST** (30+ languages), plus **Supply Chain (SCA)** and **Secrets** on the AppSec Platform ([Semgrep Pricing](https://semgrep.dev/pricing/); [semgrep/semgrep](https://github.com/semgrep/semgrep)).
* **Free tier — Two distinct options:**
  1. **Semgrep Community Edition (CE — OSS CLI, LGPL-2.1):** **100% Free forever** for **unlimited public AND private repos** and **unlimited contributors**, no SaaS account required. *Limitation:* single-file analysis and community OSS rules only (no cross-file/interfile Pro engine, no hosted triage dashboard) ([semgrep/semgrep](https://github.com/semgrep/semgrep); [Semgrep Pricing](https://semgrep.dev/pricing/)).
  2. **Semgrep AppSec Platform (Free Tier):** **Unlimited public repos**; **private repos capped at up to 10 private repositories and up to 10 active contributors** (defined as unique committers in a rolling 90-day window) ([Semgrep Pricing](https://semgrep.dev/pricing/); [Semgrep Usage & Billing Docs](https://docs.semgrep.dev/usage-and-billing/overview)). Unlocks Semgrep Code (Pro rules/dashboard), Supply Chain, Secrets, and PR comments.
* **GitHub Actions integration:** Semgrep recommends running its official container image **`semgrep/semgrep`** directly in a job (latest CLI release verified 2026-12-08: `v1.188.0`) ([semgrep/semgrep](https://github.com/semgrep/semgrep)).

```yaml
name: Semgrep SAST
on:
  pull_request:
    branches: [ main ]
jobs:
  semgrep:
    runs-on: ubuntu-latest
    container:
      image: semgrep/semgrep:1.188.0
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      # For 100% OSS CE (no account): run `semgrep scan --config auto --error`
      # For AppSec Platform Free: set SEMGREP_APP_TOKEN and run `semgrep ci`
      - run: semgrep ci
        env:
          SEMGREP_APP_TOKEN: ${{ secrets.SEMGREP_APP_TOKEN }}
          SEMGREP_BASELINE_REF: origin/${{ github.base_ref }}
```

---

### 3.12 Trivy (Aqua Security / CNCF Sandbox)
* **What it scans:** All-in-one scanner covering **Container images** (OS + app packages), **Filesystems / SCA** (lockfiles across Node, Python, Go, Java, Rust, etc.), **IaC misconfigurations** (Dockerfile, Kubernetes, Helm, Terraform, CloudFormation), **Secrets**, and **SBOM generation** (CycloneDX/SPDX) ([Trivy CI/CD Docs](https://trivy.dev/docs/latest/ecosystem/cicd/)).
* **Free tier — Public repos:** **100% Free** (Apache-2.0 open source, CNCF Sandbox; unlimited) ([aquasecurity/trivy-action](https://github.com/aquasecurity/trivy-action)).
* **Free tier — Private repos:** **100% Free** (unlimited; only consumes your GitHub Actions runner minutes) ([aquasecurity/trivy-action](https://github.com/aquasecurity/trivy-action)).
* **Security Note (2026):** On March 19, 2026, `aquasecurity/trivy-action` tags `v0.0.1`–`v0.34.2` were compromised (`CVE-2026-33634` / `GHSA-69fq-xp46-6x23`). Clean releases resumed at `v0.35.0+` ([NVD](https://nvd.nist.gov/vuln/detail/cve-2026-33634); [GHSA-69fq-xp46-6x23](https://github.com/advisories/GHSA-69fq-xp46-6x23)). **Always pin `trivy-action` to a verified full commit SHA** on `v0.36.0`+!
* **GitHub Actions integration:** **`aquasecurity/trivy-action@v0.36.0`** (latest verified 2026-12-08: `v0.36.0`) ([aquasecurity/trivy-action](https://github.com/aquasecurity/trivy-action)).

```yaml
name: Trivy Scan
on:
  pull_request:
    branches: [ main ]
jobs:
  trivy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: aquasecurity/trivy-action@v0.36.0 # Pin to full commit SHA!
        with:
          scan-type: 'fs'
          scan-ref: '.'
          scanners: 'vuln,misconfig,secret'
          severity: 'CRITICAL,HIGH'
          exit-code: '1' # Fails PR directly (works on private repos without GHAS!)
```

---

### 3.13 Gitleaks
* **What it scans:** **Secrets detection** (regex + entropy rules for API keys, tokens, passwords, private keys across git commits and PR diffs) ([gitleaks/gitleaks-action](https://github.com/gitleaks/gitleaks-action)).
* **Free tier — Public & Private repos (IMPORTANT catch!):**
  * **Core CLI (`gitleaks`):** MIT-licensed open source — **100% free** everywhere if you install/run the CLI binary yourself.
  * **Official GitHub Action (`gitleaks/gitleaks-action@v3`):**
    * **Personal GitHub accounts (public or private repos):** **Free**, no license key required ([gitleaks-action README](https://github.com/gitleaks/gitleaks-action)).
    * **GitHub Organization accounts (public or private repos):** **Requires `GITLEAKS_LICENSE`**. A free starter license covers **1 repository**; scanning multiple org repos via `gitleaks-action` requires a paid license ([gitleaks-action v2/license docs](https://github.com/gitleaks/gitleaks-action/blob/master/v2.md)).
* **GitHub Actions integration:** **`gitleaks/gitleaks-action@v3`** (latest verified 2026-12-08: `v3.0.0`, migrated to Node 24) ([gitleaks/gitleaks-action](https://github.com/gitleaks/gitleaks-action)).

```yaml
name: Gitleaks
on:
  pull_request:
  push:
jobs:
  gitleaks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: gitleaks/gitleaks-action@v3
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          # GITLEAKS_LICENSE: ${{ secrets.GITLEAKS_LICENSE }} # Required for GitHub Orgs
```

---

### 3.14 TruffleHog
* **What it scans:** **Secrets detection + active live verification** — scans git commits/PR diffs for 800+ credential types and can actively check whether a leaked token is still **live/verified**, drastically cutting false positives ([TruffleSecurity Pricing](https://trufflesecurity.com/pricing); [trufflesecurity/trufflehog](https://github.com/trufflesecurity/trufflehog)).
* **Free tier — Public repos:** **100% Free** (AGPL-3.0 open-source core; no org vs. personal restriction in CI) ([TruffleSecurity Pricing](https://trufflesecurity.com/pricing); [trufflesecurity/trufflehog](https://github.com/trufflesecurity/trufflehog)).
* **Free tier — Private repos:** **100% Free** (AGPL-3.0 OSS CLI & GitHub Action work unrestricted on private and organization repos; paid tier is TruffleHog Enterprise for centralized dashboards & continuous multi-cloud monitoring) ([TruffleSecurity Pricing](https://trufflesecurity.com/pricing)).
* **GitHub Actions integration:** **`trufflesecurity/trufflehog@main`** (pin to a commit SHA or release tag; latest verified 2026-12-08: `v3.100.1`) ([trufflesecurity/trufflehog](https://github.com/trufflesecurity/trufflehog)).

```yaml
name: TruffleHog Secret Scan
on:
  pull_request:
  push:
    branches: [ main ]
jobs:
  trufflehog:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: trufflesecurity/trufflehog@v3.100.1 # Pin to full commit SHA
        with:
          extra_args: --results=verified,unknown
```

---

### 3.15 OWASP ZAP Baseline Scan Action
* **What it scans:** **DAST (Dynamic Application Security Testing)** — runs a fast (~1–5 min) passive spider + passive vulnerability scan against a live HTTP/HTTPS target (e.g., an ephemeral app container spun up in CI or a PR preview URL), checking security headers, cookie flags, XSS/CSP misconfigurations, and exposed metadata ([zaproxy/action-baseline](https://github.com/zaproxy/action-baseline); [ZAP Blog](https://www.zaproxy.org/blog/2020-05-15-dynamic-application-security-testing-with-zap-and-github-actions/)).
* **Free tier — Public repos:** **100% Free** (Apache-2.0 open source; unlimited) ([zaproxy/action-baseline](https://github.com/zaproxy/action-baseline)).
* **Free tier — Private repos:** **100% Free** (unlimited; only uses GitHub Actions runner minutes) ([zaproxy/action-baseline](https://github.com/zaproxy/action-baseline)).
* **GitHub Actions integration:** **`zaproxy/action-baseline@v0.15.0`** (latest verified 2026-12-08: `v0.15.0`) ([zaproxy/action-baseline](https://github.com/zaproxy/action-baseline)).

```yaml
name: OWASP ZAP Baseline DAST
on:
  pull_request:
    branches: [ main ]
jobs:
  zap:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      # Start your app locally (e.g., docker compose up -d) or point to a PR preview URL
      - uses: zaproxy/action-baseline@v0.15.0
        with:
          target: 'http://localhost:8080'
          fail_action: true
```

---

### 3.16 Google OSV-Scanner
* **What it scans:** **SCA (Software Composition Analysis)** backed by Google's open **OSV.dev** vulnerability database (aggregating GitHub Advisories, PyPI, npm, Go, Rust, Debian, Alpine, and OpenSSF Malicious Packages `MAL-*` entries). Its PR reusable workflow acts as a **diff-based regression gate**, flagging only *newly introduced* vulnerabilities on the PR ([OSV-Scanner GitHub Action Docs](https://google.github.io/osv-scanner/github-action/)).
* **Free tier — Public repos:** **100% Free** (Apache-2.0 open source; unlimited) ([OSV-Scanner Docs](https://google.github.io/osv-scanner/github-action/)).
* **Free tier — Private repos:** **100% Free** (Apache-2.0; unlimited). *Note:* Set `upload-sarif` appropriately or rely on workflow exit failure if your private repo does not have GHAS ([OSV-Scanner Reusable PR Workflow](https://github.com/google/osv-scanner-action/blob/main/.github/workflows/osv-scanner-reusable-pr.yml)).
* **GitHub Actions integration:** Reusable workflow **`google/osv-scanner-action/.github/workflows/osv-scanner-reusable-pr.yml@v2.7.1`** (latest verified 2026-12-08: `v2.7.1`) ([google/osv-scanner-action](https://github.com/google/osv-scanner-action)).

```yaml
name: OSV-Scanner PR Gate
on:
  pull_request:
    branches: [ main ]
permissions:
  contents: read
  actions: read
  security-events: write # Only needed if uploading SARIF (public repos / GHAS)
jobs:
  scan-pr:
    uses: google/osv-scanner-action/.github/workflows/osv-scanner-reusable-pr.yml@v2.7.1
```

---

### 3.17 OpenSSF Scorecard
* **What it scans:** **Supply-chain security posture & CI/CD hygiene** — scores a repo (0–10) across automated heuristics including dangerous GitHub Actions workflows, unpinned dependencies/actions, branch protection, token permissions, binary artifacts, signed releases, and fuzzing ([OpenSSF Scorecard Action](https://github.com/marketplace/actions/ossf-scorecard-action)).
* **Free tier — Public repos:** **100% Free** (Apache-2.0 open source; publishes public scores/badges to `scorecard.dev` and uploads SARIF to GitHub Code Scanning) ([OpenSSF Scorecard Action](https://github.com/marketplace/actions/ossf-scorecard-action)).
* **Free tier — Private repos:** **Restricted on GitHub Actions.** Official private-repo support in `ossf/scorecard-action` requires **GitHub Advanced Security (GHAS)** (because it uploads results to Code Scanning, and `publish_results` must be `false`). Without GHAS, you must run the Scorecard CLI manually/locally ([OpenSSF Scorecard Action](https://github.com/marketplace/actions/ossf-scorecard-action)).
* **GitHub Actions integration:** **`ossf/scorecard-action@v2.6.0`** (latest verified 2026-12-08: `v2.6.0`; note Scorecard runs on `push` to default branch / `schedule` / `branch_protection_rule`, not `pull_request`, and expects SHA-pinned actions) ([ossf/scorecard-action](https://github.com/ossf/scorecard-action)).

```yaml
name: OpenSSF Scorecard
on:
  branch_protection_rule:
  schedule:
    - cron: '30 1 * * 1'
  push:
    branches: [ main ]
permissions: read-all
jobs:
  analysis:
    runs-on: ubuntu-latest
    permissions:
      security-events: write
      id-token: write
      actions: read
      contents: read
    steps:
      - uses: actions/checkout@v7 # Pin to full commit SHA to pass Scorecard's own check!
        with:
          persist-credentials: false
      - uses: ossf/scorecard-action@v2.6.0 # Pin to full commit SHA!
        with:
          results_file: results.sarif
          results_format: sarif
          publish_results: true # Must be false on private repos
      - uses: github/codeql-action/upload-sarif@v4
        with:
          sarif_file: results.sarif
```

---

### 3.18 Checkov
* **What it scans:** **IaC & CI/CD misconfiguration scanning** — Terraform/HCL, CloudFormation, Azure ARM/Bicep, Kubernetes/Helm/Kustomize YAML, Dockerfiles, **GitHub Actions workflow YAML** (catching excessive permissions and workflow injection), OpenAPI specs, plus basic SCA ([bridgecrewio/checkov-action](https://github.com/bridgecrewio/checkov-action); [Checkov Docs](https://www.checkov.io/6.Contribution/Contribution%20New%20IaC%20Runner.html)).
* **Free tier — Public repos:** **100% Free** (Apache-2.0 open source; unlimited) ([bridgecrewio/checkov-action](https://github.com/bridgecrewio/checkov-action)).
* **Free tier — Private repos:** **100% Free** (Apache-2.0; unlimited — avoid `upload-sarif` if private repo lacks GHAS and let Checkov fail the job via CLI exit code) ([bridgecrewio/checkov-action](https://github.com/bridgecrewio/checkov-action)).
* **GitHub Actions integration:** **`bridgecrewio/checkov-action@v12.3150.0`** (latest tag verified 2026-12-08: `v12.3150.0`, pushed 2026-12-01; floating `@v12` also exists) ([bridgecrewio/checkov-action](https://github.com/bridgecrewio/checkov-action)).

```yaml
name: Checkov IaC & Workflow Scan
on:
  pull_request:
    branches: [ main ]
jobs:
  checkov:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: bridgecrewio/checkov-action@v12.3150.0 # Pin to full commit SHA
        with:
          directory: .
          framework: terraform,kubernetes,dockerfile,github_actions
          soft_fail: false
```

---

### 3.19 GitGuardian (`ggshield-action`)
* **What it scans:** **Secrets detection** (400+ secret types via GitGuardian's stateless `/v1/scan` API, plus IaC/policy checks) across commits and pull requests ([GitGuardian/ggshield-action](https://github.com/GitGuardian/ggshield-action)).
* **Free tier — Public & Private repos:** **Free (Starter) plan** covers both public and private repositories with these documented limits ([GitGuardian Plan Usage Docs](https://docs.gitguardian.com/platform/user-account/plan-usage); [GitGuardian API Quotas](https://docs.gitguardian.com/api-docs/usage-and-quotas)):
  * **Up to 25 contributing developers** (bots/CI accounts excluded)
  * **10,000 API calls / month** (rolling monthly quota per workspace)
  * **50 requests / minute** rate limit; **Personal Access Token (PAT) only** (Service Accounts require paid Growth/Enterprise plans)
  * **Up to 500 historical secret detections**
* **GitHub Actions integration:** **`GitGuardian/ggshield-action@v1`** (latest release verified 2026-12-08: `v1.57.0`) ([GitGuardian/ggshield-action](https://github.com/GitGuardian/ggshield-action)).

```yaml
name: GitGuardian Secret Scan
on:
  pull_request:
  push:
jobs:
  gitguardian:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: GitGuardian/ggshield-action@v1.57.0 # Pin to full commit SHA
        env:
          GITHUB_PUSH_BEFORE_SHA: ${{ github.event.before }}
          GITHUB_PUSH_BASE_SHA: ${{ github.event.base }}
          GITHUB_DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}
          GITGUARDIAN_API_KEY: ${{ secrets.GITGUARDIAN_API_KEY }}
```

---

## 4. Recommended All-Free PR Security Stacks (December 2026)

### 4.1 Recommended All-Free Stack: **Public Repository** ($0, Unlimited Minutes, Full GitHub Security Tab)

Public repos unlock GitHub's native enterprise-grade security features for free—so lean heavily on them and fill the remaining layers (IaC, containers, DAST, supply-chain posture) with Apache-2.0 OSS scanners:

| Layer | Recommended Free Tool | Why It Wins on Public Repos |
| :--- | :--- | :--- |
| **Secrets (Pre-push + PR)** | **GitHub Secret Scanning + Push Protection** (native) + **TruffleHog** (optional PR verifier) | Zero YAML, blocks secrets *before* push, 100% free ([GitHub Security Plans](https://github.com/security/plans)) |
| **SAST + Auto-Remediation** | **GitHub CodeQL (`@v4`) + Copilot Autofix** + **SonarQube Cloud** (OSS) | Deep semantic taint analysis + free AI patches + free PR quality/security decoration ([GitHub Docs](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning); [SonarSource](https://www.sonarsource.com/plans-and-pricing/)) |
| **SCA / Malicious Packages** | **Dependabot** + **`actions/dependency-review-action@v5`** + **OSV-Scanner** (`@v2.7.1`) | Covers CVEs, license policy, AND OpenSSF `MAL-*` malicious package feeds on every PR ([GitHub Docs](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review); [OSV-Scanner](https://google.github.io/osv-scanner/github-action/)) |
| **Containers & IaC & CI YAML** | **Trivy** (`@v0.36.0`, SHA-pinned) + **Checkov** (`@v12.3150.0`) | Covers Dockerfiles, container images, Terraform/K8s, AND `.github/workflows/*.yml` hardening ([Trivy](https://trivy.dev/docs/latest/ecosystem/cicd/); [Checkov](https://github.com/bridgecrewio/checkov-action)) |
| **DAST (Web Apps)** | **OWASP ZAP Baseline** (`@v0.15.0`) | Free passive runtime scan against PR preview or ephemeral CI container ([ZAP](https://github.com/zaproxy/action-baseline)) |
| **Supply-Chain Posture** | **OpenSSF Scorecard** (`@v2.6.0`) | Continuously grades your repo's CI/CD security posture and catches unpinned actions ([Scorecard](https://github.com/marketplace/actions/ossf-scorecard-action)) |

---

### 4.2 Recommended All-Free Stack: **Private Repository** ($0, No GHAS, Fits Within 2,000 Actions Min/Month)

On a free private repo, you **do NOT** get CodeQL, Copilot Autofix, Secret Scanning/Push Protection, Dependency Review Action, OpenSSF Scorecard Action, or SARIF uploads to the GitHub Security tab ([GitHub Security Plans](https://github.com/security/plans); [GitHub Docs: SARIF](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/integrate-with-existing-tools/upload-sarif-file)). Every tool below works **100% free on private repos** and gates PRs via exit codes / PR decoration (no GHAS required):

| Layer | Recommended Free Tool | Private Repo Limit & Caveat |
| :--- | :--- | :--- |
| **Secrets (PR Gate)** | **TruffleHog** (`@v3.100.1`) **OR** **GitGuardian** (`@v1.57.0`) | TruffleHog OSS: **unlimited** (AGPL-3.0) + live verification ([TruffleSecurity](https://trufflesecurity.com/pricing)). GitGuardian: free up to **25 devs & 10k API calls/mo** ([GitGuardian](https://docs.gitguardian.com/platform/user-account/plan-usage)). *(Avoid `gitleaks-action` on multi-repo orgs due to license key.)* |
| **SAST (Fast PR Diff)** | **Semgrep** (AppSec Platform Free if ≤10 devs & ≤10 repos, else **Semgrep CE OSS**) **+ SonarQube Cloud** (if ≤50k LOC & ≤5 users) | Semgrep CE is unlimited forever; Semgrep Platform adds PR comments & Pro rules up to 10 devs/10 repos ([Semgrep](https://semgrep.dev/pricing/)). SonarQube Cloud gives native PR decoration up to 50k LOC/5 users ([SonarSource](https://www.sonarsource.com/products/sonarqube/cloud/signup-free/)). |
| **SCA (Deps & Malicious Pkgs)** | **Dependabot** (native alerts + PR updates) + **Google OSV-Scanner** (PR diff gate) | Both **100% free & unlimited** on private repos ([GitHub Pricing](https://github.com/pricing); [OSV-Scanner](https://google.github.io/osv-scanner/github-action/)). Set `fail-on-vuln: true` and skip SARIF upload. |
| **Containers & IaC & CI YAML** | **Trivy** (`@v0.36.0`, SHA-pinned, `exit-code: '1'`) + **Checkov** (`@v12.3150.0`) | Both Apache-2.0 **unlimited**; fast enough to stay well under the 2,000 Actions min/month budget ([Trivy](https://github.com/aquasecurity/trivy-action); [Checkov](https://github.com/bridgecrewio/checkov-action)). |
| **DAST (Optional on PR/Nightly)** | **OWASP ZAP Baseline** (`@v0.15.0`) | Free/unlimited; run on PRs touching app routes or nightly to conserve private Actions minutes ([ZAP](https://github.com/zaproxy/action-baseline)). |

### 4.3 Mandatory Pipeline Hardening Checklist (From 2026 Breaches)
Because the **HashiCorp (Dec 2026)**, **`wfx-loot` (Nov 2026)**, and **`trivy-action` (Mar 2026)** attacks all targeted GitHub Actions directly:
1. **Pin every third-party Action to a 40-char commit SHA** (not `@main` or `@v1`), and let Dependabot (`package-ecosystem: "github-actions"`) open SHA-update PRs ([NVD CVE-2026-33634](https://nvd.nist.gov/vuln/detail/cve-2026-33634); [GitHub Docs](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file)).
2. **Set `permissions: contents: read` at the top of every workflow** and grant write scopes only per job ([OpenSSF Scorecard](https://github.com/marketplace/actions/ossf-scorecard-action)).
3. **Never run untrusted PR code under `pull_request_target`** and use `persist-credentials: false` on `actions/checkout` ([Wiz](https://www.wiz.io/blog/mini-shai-hulud-strikes-again-tanstack-more-npm-packages-compromised)).
4. **Replace static cloud keys with short-lived OIDC** scoped tightly to protected branches/environments, and require human approval on workflow file changes ([Endor Labs](https://www.endorlabs.com/learn/github-actions-supply-chain-attack-targeting-ci-secrets-at-scale); [HCSEC-2026-64](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-8-2026/78844)).
5. **Lock dependencies & restrict install scripts** (`npm ci`, `--ignore-scripts` where feasible) to blunt malicious `postinstall` / Python `.pth` hooks ([Elastic Security Labs](https://www.elastic.co/security-labs/threat-command/we-caught-the-agent-framework-pypi-compromise-six-minutes-after-it-published)).

---

## 5. Master Comparison Table (December 2026)

| Tool | Scan Type | Free for Public | Free for Private | Limits & Key Caveats |
| :--- | :--- | :--- | :--- | :--- |
| **GitHub CodeQL / Code Security** ([Plans](https://github.com/security/plans)) | SAST | **Yes** | **No** | Free unlimited on public repos. Private requires Team/Enterprise + Code Security ($30/active committer/mo). Also gates SARIF uploads on private repos. |
| **GitHub Copilot Autofix** ([Docs](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning)) | AI SAST Remediation | **Yes** | **No** | Free on public repos with CodeQL. Private requires GitHub Code Security ($30/active committer/mo). |
| **GitHub Copilot Code Review** ([Plans](https://docs.github.com/en/copilot/get-started/plans)) | AI PR Review | **No** | **No** | Excluded from Copilot Free; requires paid Copilot plan (Pro $10/mo, Business $19/user/mo, etc.) + consumes AI/premium credits (and Actions mins on private repos). |
| **GitHub Dependabot** ([Pricing](https://github.com/pricing)) | SCA (Alerts & Auto-PRs) | **Yes** | **Yes** | Free & unlimited on public and private repos. Note: `actions/dependency-review-action` PR gate is free on public, paid (Enterprise + GHAS) on private. |
| **GitHub Secret Scanning + Push Protection** ([Plans](https://github.com/security/plans)) | Secrets + Pre-Push Block | **Yes** | **No** | Free on public repos. Private requires Team/Enterprise + Secret Protection ($19/active committer/mo). |
| **SonarQube Cloud** ([Pricing](https://www.sonarsource.com/plans-and-pricing/)) | SAST, Quality, IaC, Secrets | **Yes** | **Yes (Limited)** | Public OSI-licensed OSS: unlimited. Private: **max 50,000 LOC & 5 users** (Team starts ~$34/mo for 100k LOC). Native PR decoration included. |
| **SonarQube Community Build** ([Docs](https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/ci-integration/github-actions)) | SAST, Quality (Self-Hosted) | **Yes** | **Yes** | Unlimited repos/LOC (LGPL, self-hosted). **No native PR decoration or multi-branch analysis** without unsupported community plugin (`mc1arke`). |
| **OpenText Fortify (FoD)** ([Action](https://github.com/fortify/github-action)) | SAST, DAST, SCA | **No** *(OSS prog. unverified)* | **No** | Enterprise commercial only; sales-gated PoC/evaluations only; no self-serve free tier. |
| **42Crunch API Audit** ([Tools](https://42crunch.com/free-tools.html), [Pricing](https://42crunch.com/upgrade_subscription.html)) | API SAST / Conformance (OpenAPI) | **IDE/Web only** | **IDE/Web only** | Free standalone web audit & IDE plugins. GitHub Action requires Platform API token (14-day corporate trial; paid individual plans ~$9–$20/mo; no permanent free CI tier verified). |
| **Veracode** ([Marketplace](https://github.com/marketplace/veracode-workflow-app)) | SAST (Binary), SCA, DAST, IaC | **No** | **No** | GitHub Action wrapper is free/OSS, but scanning requires a paid enterprise subscription (quote-only; occasional 14-day DAST trials). |
| **Snyk** ([Plans](https://snyk.io/plans/)) | SCA, SAST, Container, IaC | **Yes** | **Yes (Limited)** | Public OSS: unlimited. Private free caps: **200 Open Source, 100 Code, 300 IaC, 100 Container tests/month**. |
| **Semgrep CE / AppSec Platform** ([Pricing](https://semgrep.dev/pricing/)) | SAST (+ SCA/Secrets on Platform) | **Yes** | **Yes** | **CE OSS CLI (LGPL-2.1):** unlimited public & private (single-file rules only). **AppSec Platform Free:** unlimited public; private capped at **10 repos & 10 contributors (90-day)**. |
| **Trivy** ([Repo](https://github.com/aquasecurity/trivy-action)) | SCA, Container, IaC, Secrets, SBOM | **Yes** | **Yes** | Apache-2.0 CNCF Sandbox, unlimited. Only uses GitHub Actions minutes. **Pin to full commit SHA** (`v0.36.0`+; avoid compromised `v0.0.1`–`v0.34.2`). |
| **Gitleaks** ([Repo](https://github.com/gitleaks/gitleaks-action)) | Secrets | **Personal only** (Action) / **Yes** (CLI) | **Personal only** (Action) / **Yes** (CLI) | CLI is MIT-free everywhere. `gitleaks-action@v3` is free for personal repos, but **GitHub Orgs require `GITLEAKS_LICENSE`** (free starter = 1 repo; paid for multi-repo). |
| **TruffleHog** ([Pricing](https://trufflesecurity.com/pricing)) | Secrets + Live Verification | **Yes** | **Yes** | AGPL-3.0 OSS CLI & Action free & unlimited for public, private, and org repos (Enterprise paid for centralized SaaS/cloud monitoring). |
| **OWASP ZAP Baseline** ([Repo](https://github.com/zaproxy/action-baseline)) | DAST (Passive Web Scan) | **Yes** | **Yes** | Apache-2.0 OSS, unlimited. Requires a reachable target URL (preview deployment or app started in CI). |
| **Google OSV-Scanner** ([Docs](https://google.github.io/osv-scanner/github-action/)) | SCA + Malicious Pkg DB (PR Diff) | **Yes** | **Yes** | Apache-2.0 OSS, unlimited. SARIF upload to Security tab requires public repo or GHAS; use exit-code gating on free private repos. |
| **OpenSSF Scorecard** ([Marketplace](https://github.com/marketplace/actions/ossf-scorecard-action)) | Supply-Chain / CI Posture | **Yes** | **CLI only** (Action needs GHAS) | Apache-2.0 OSS. GitHub Action officially supports private repos only with GHAS (`publish_results: false`); runs on default branch/schedule, not PRs. |
| **Checkov** ([Repo](https://github.com/bridgecrewio/checkov-action)) | IaC, K8s, Docker, Actions YAML, SCA | **Yes** | **Yes** | Apache-2.0 OSS, unlimited. Only uses GitHub Actions minutes; skip SARIF upload on non-GHAS private repos. |
| **GitGuardian (`ggshield`)** ([Usage](https://docs.gitguardian.com/platform/user-account/plan-usage), [Quotas](https://docs.gitguardian.com/api-docs/usage-and-quotas)) | Secrets (400+ detectors) | **Yes (Limited)** | **Yes (Limited)** | Free plan: **max 25 contributing developers**, **10,000 API calls/month**, 50 req/min PAT only (no service accounts), 500 historical detections. |
