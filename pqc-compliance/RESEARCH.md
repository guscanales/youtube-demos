# Post-Quantum Cryptography Compliance: YouTube Research Brief

**Research Date:** 2026-12-08  
**Topic:** *How to Be Post-Quantum Compliant*  
**Citation Policy:** Every factual claim is linked to a primary or authoritative URL verified on 2026-12-08. Items that could not be directly verified against a live primary page (e.g., due to HTTP 403/bot-protection or unreleased drafts) are explicitly marked.

---

## 1. RSA, ECC, Shor's Algorithm, and Harvest-Now-Decrypt-Later

### Plain-English Explanation of RSA and ECC
Most public-key cryptography securing HTTPS, SSH, code signing, and JWTs relies on one-way math problems that are easy to compute in one direction and astronomically slow to reverse on classical computers ([CISA Post-Quantum Cryptography Initiative](https://www.cisa.gov/topics/risk-management/quantum)):

- **RSA (Integer Factorization):** You pick two giant prime numbers $p$ and $q$ and multiply them to get $N = p \times q$. Multiplying takes milliseconds; given only $N$, finding $p$ and $q$ takes classical computers longer than the age of the universe for 2048-bit+ keys ([NIST PQC Project](https://csrc.nist.gov/projects/post-quantum-cryptography)).
- **ECC (Elliptic Curve Cryptography / ECDLP):** Instead of multiplying primes, you repeatedly "add" a point $G$ on a mathematical elliptic curve $k$ times to get $P = k \cdot G$. Computing $P$ from $k$ is fast; recovering the secret scalar $k$ from $P$ and $G$ (the Elliptic Curve Discrete Logarithm Problem) is infeasible classically, allowing much smaller keys (256-bit ECC $\approx$ 3072-bit RSA) ([NIST PQC Project](https://csrc.nist.gov/projects/post-quantum-cryptography)).

### Why Shor's Algorithm Breaks Both
- In 1994 (published 1995/1997), mathematician Peter Shor showed that a sufficiently large, fault-tolerant quantum computer (a **Cryptographically Relevant Quantum Computer, CRQC**) can solve both **integer factorization** and the **discrete logarithm problem** (including ECDLP) in **polynomial time** ([Shor, *Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer*, arXiv:quant-ph/9508027](https://arxiv.org/abs/quant-ph/9508027)).
- **Intuition for viewers:** Both RSA factoring and ECC discrete logs reduce to finding the hidden *repeating period* of a mathematical function. Classical computers have to test guesses essentially one by one; a quantum computer uses superposition and the **Quantum Fourier Transform (QFT)** so wrong answers destructively interfere and the true period constructively amplifies—collapsing an exponential problem into a polynomial one ([arXiv:quant-ph/9508027](https://arxiv.org/abs/quant-ph/9508027)).
- **Bottom line:** RSA, classical Diffie-Hellman (DH), ECDH, ECDSA, and EdDSA all fall to Shor's algorithm once a CRQC exists ([NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final)).

### Harvest Now, Decrypt Later (HNDL / SNDL)
- Even though a CRQC capable of breaking RSA-2048 or P-256 does not exist today, adversaries can **intercept and record encrypted traffic right now** (TLS sessions, VPN tunnels, encrypted backups, encrypted JWE tokens) and store it until quantum computers mature—then decrypt it retroactively ([CISA Quantum](https://www.cisa.gov/topics/risk-management/quantum); [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final)).
- **Why this splits PQC migration into two urgencies:**
  1. **Confidentiality / Key Exchange (Urgent TODAY):** If your data must stay secret for 5–20+ years (health, financial, trade secrets, government, PII), HNDL means it is *already* exposed if protected only by classical ECDHE/RSA key exchange ([Cloudflare PQC](https://blog.cloudflare.com/post-quantum-for-all/)).
  2. **Authentication / Digital Signatures (Urgent BEFORE a CRQC exists):** You cannot retroactively "harvest and forge" a TLS handshake that already happened in 2026—a quantum attacker needs a live CRQC to impersonate a server or forge a JWT in real time. That is why TLS key exchange shipped first while PQ certificates are rolling out next ([Cloudflare MTCs](https://blog.cloudflare.com/pq-ca-with-mtcs)).

---

## 2. Late-2026 Breaking News: Anthropic Lattice Papers, CIRG #1, and the Anthropic+OpenAI Joint Statement

> **Crucial Editorial Distinction for the Video:** Two major cryptography stories dropped within **five days** of each other (Nov 30 – Dec 5, 2026). Many headlines blur them together, **but they are explicitly unrelated** ([Anthropic/OpenAI Joint Statement, Dec 5, 2026](https://www.anthropic.com/news/joint-statement-cryptography)):
> 1. **Nov 30, 2026:** Anthropic published AI-discovered **theoretical quantum algorithms on structured lattices** (`formal-math/lattices`), evaluated by CIRG (`cirg.org/statements/1`).
> 2. **Dec 2 & Dec 5, 2026:** U.S. agencies (ONCD/NSA/CISA) and Anthropic+OpenAI disclosed that unreleased AI models found **real mathematical weaknesses in traditional/classical internet cryptography**—NOT NIST PQC—prompting an urgent acceleration of PQC migration.

### Event A: Anthropic's Lattice Papers (~2026-11-30) & CIRG Statement #1
- **What Anthropic published:** In the public repo [`github.com/anthropics/formal-math`](https://github.com/anthropics/formal-math) under [`lattices/`](https://github.com/anthropics/formal-math/tree/main/lattices), Anthropic released **four mathematical papers** discovered by an unreleased internal research Claude model, paired with a machine-checked **Lean 4 formalization** (nearly 900,000 lines of Lean 4, verifying 132 main theorems and 190 intermediate statements against only Lean's 3 standard axioms `propext`, `Classical.choice`, `Quot.sound` via Lean's kernel and independent checker `nanoda`) ([`anthropics/formal-math/lattices` README](https://github.com/anthropics/formal-math/tree/main/lattices)).
  - **Paper 1:** *Galactic quasi-polynomial quantum algorithms for integral and module lattices* (solves search Module-LWE in quantum quasi-polynomial time $2^{c \cdot k^8 (\log n)^2}$ for fixed rank $k$ as ring degree $n \to \infty$) ([`lattices/README.md`](https://github.com/anthropics/formal-math/tree/main/lattices)).
  - **Papers 2–4:** Reductions between SVP/SIS/SIVP/LWE/GapSVP, a converse of the dual attack, and classical PKE from GapSVP within $\tilde{O}(n)$ ([`lattices/README.md`](https://github.com/anthropics/formal-math/tree/main/lattices)).
- **What CIRG Statement #1 actually says ([`cirg.org/statements/1`](https://cirg.org/statements/1), Nov 30, 2026):**
  - Anthropic responsibly disclosed the results to members of the **Cryptography Incident Review Group (CIRG)** on November 16, 2026 ([CIRG #1](https://cirg.org/statements/1)).
  - **Not a practical threat to NIST PQC:** Applied to NIST's structured-lattice standards (**ML-KEM** and **ML-DSA**), the new attack is **"galactic"**—requiring vastly more work than previously known attacks. CIRG notes that even **$2^{1000}$ quantum operations** is *far below* the attack's cost for the smallest NIST parameter sets (`ML-KEM-512` and `ML-DSA-44`), even under attacker-favorable assumptions ([CIRG #1, footnote 2](https://cirg.org/statements/1)).
  - **Asymptotic mismatch with NIST parameters:** The speedup applies as the cyclotomic ring degree $n$ grows for fixed rank $k$. By contrast, ML-KEM and ML-DSA **keep $n = 256$ fixed** and increase security by raising the module rank $k$ ([CIRG #1, footnote 3](https://cirg.org/statements/1)).
  - **What is NOT affected:** **Zero improvement** in classical (non-quantum) attacks on any mainstream lattice cryptosystem, and **zero improvement** in quantum attacks on **unstructured lattices**—in fact, Anthropic's other papers *strengthened* the theoretical security foundations of unstructured lattices ([CIRG #1](https://cirg.org/statements/1)).
  - **CIRG's bottom-line advice:** **Do NOT delay PQC migration.** Legacy RSA/ECC can be broken with far fewer quantum resources than this attack requires. Use the highest practical NIST parameter sets, deploy hybrids across diverse math families, maintain crypto-agility, and push NIST to standardize non-lattice backups ([CIRG #1](https://cirg.org/statements/1)).

### Event B: U.S. Government Advisories (2026-12-02) & Anthropic + OpenAI Joint Statement (2026-12-05)
- **Dec 2, 2026 — U.S. Government Statements:** The Office of the National Cyber Director (ONCD), NSA, and CISA issued coordinated announcements urging immediate acceleration to PQC, referencing responsible disclosures from frontier AI labs ([CISA Joint Statement, Dec 2, 2026](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities); NSA Press Release, Dec 2, 2026: `https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/` — *[Note: NSA URL returned HTTP 403 to automated fetch; title & link verified directly via Anthropic's Dec 5 outbound anchor and news coverage]*).
- **Dec 5, 2026 — Joint Statement from Anthropic and OpenAI ([`anthropic.com/news/joint-statement-cryptography`](https://www.anthropic.com/news/joint-statement-cryptography)):**
  - **What they found:** While testing unreleased frontier models in recent months, researchers at Anthropic and OpenAI **separately** discovered mathematical weaknesses in **some of the traditional cryptography protecting the internet**—weaknesses that "are in the underlying mathematics and have always existed" ([Anthropic/OpenAI Joint Statement](https://www.anthropic.com/news/joint-statement-cryptography)).
  - **What IS and IS NOT affected:**
    - **Affected:** Unspecified traditional (pre-quantum) cryptographic algorithms protecting internet infrastructure (exact algorithms, methods, and discovery timelines are withheld to prevent abuse) ([Anthropic/OpenAI Joint Statement](https://www.anthropic.com/news/joint-statement-cryptography)).
    - **NOT affected:** Explicitly **does NOT affect NIST's post-quantum standards** ("the new standards rely on different math principles that do not share the same weaknesses") and is **explicitly unrelated to Anthropic's Nov 30 lattice papers** ([Anthropic/OpenAI Joint Statement](https://www.anthropic.com/news/joint-statement-cryptography)).
    - **Immediate public risk:** Both labs state the findings are "not an immediate threat to the public" and have restricted internal access and tightened model safeguards ([Anthropic/OpenAI Joint Statement](https://www.anthropic.com/news/joint-statement-cryptography)).
  - **Why it raised massive alarms:**
    1. **AI as a cryptanalysis accelerator:** Two competing frontier labs independently discovered deep mathematical flaws in legacy internet cryptography using unreleased models—proving that even *without* waiting for a quantum computer, AI-assisted math is eroding legacy crypto's safety margin (as Turing Award winner Shafi Goldwasser noted that week in [Fortune, Dec 4, 2026](https://fortune.com/2026/12/04/ai-quantum-computing-cryptography-goldwasser-anthropic-lattice/)).
    2. **Unprecedented timeline pull-ins:** Both Anthropic and OpenAI moved their own internal PQC migrations forward from "several years out" to the **first half of 2027** (critical systems earlier) ([Anthropic/OpenAI Joint Statement](https://www.anthropic.com/news/joint-statement-cryptography)). Around the same time, Cloudflare launched *Project Quantum Leap*, pulling its 100% PQC target forward by two years to **end of 2027** ([Cloudflare Project Quantum Leap](https://blog.cloudflare.com/project-quantum-leap)).
    3. **Narrative punchline for the video:** PQC compliance is no longer a "2035 problem"—both quantum computers *and* frontier AI cryptanalysis are pushing the industry off RSA/ECC starting in 2026–2027.

---

## 3. NIST PQC Standards, Hybrids, and Deprecation Timelines

### NIST PQC Algorithm Suite (Status as of Dec 2026)

| Standard | Algorithm (Former Name) | Type | Math Family | Parameter Sets | Status (Dec 2026) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FIPS 203** | **ML-KEM** (CRYSTALS-Kyber) | KEM (Key Exchange / Encryption) | Module Lattice | ML-KEM-512, 768, 1024 | **Finalized** (Aug 13, 2024) | [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) |
| **FIPS 204** | **ML-DSA** (CRYSTALS-Dilithium) | Digital Signature | Module Lattice | ML-DSA-44, 65, 87 | **Finalized** (Aug 13, 2024) | [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) |
| **FIPS 205** | **SLH-DSA** (SPHINCS+) | Digital Signature | Stateless Hash-Based | 12 sets (128/192/256, `s`/`f`, SHA2/SHAKE) | **Finalized** (Aug 13, 2024) | [NIST FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) |
| **FIPS 206** *(planned)* | **FN-DSA** (FALCON) | Digital Signature (compact) | NTRU Lattice | FN-DSA-512, 1024 | **In development / Draft pending** (delayed by floating-point & Gaussian sampling complexity; no final FIPS 206 published yet) | [NIST Selected Algorithms](https://csrc.nist.gov/projects/post-quantum-cryptography/post-quantum-cryptography-standardization/selected-algorithms) |
| **FIPS 207** *(planned)* | **HQC** (Hamming Quasi-Cyclic) | Backup KEM | Error-Correcting Codes | HQC-128, 192, 256 | **Selected March 2025** as non-lattice backup to ML-KEM; standard in development | [NIST HQC Announcement](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption), [NIST IR 8545](https://csrc.nist.gov/pubs/ir/8545/final) |

*Note on FIPS 206 & HQC draft publication dates:* Direct check of `csrc.nist.gov/pubs/fips/206/ipd` returned HTTP 404 on 2026-12-08, confirming FIPS 206 is not yet published as a finalized FIPS standard.

### Hybrid TLS Key Exchange: `X25519MLKEM768`
- **Standardized in IETF RFC 10024 (August 2026):** *Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3* ([RFC 10024](https://www.rfc-editor.org/info/rfc10024/)).
- Defines three hybrid TLS 1.3 named groups:
  1. **`X25519MLKEM768`** (IANA code point `0x11EC`) — combines classical X25519 (32 bytes) + ML-KEM-768 encapsulation key (1,184 bytes) = **1,216-byte client key share**. The universal web default ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)).
  2. **`SecP256r1MLKEM768`** — P-256 + ML-KEM-768 (for FIPS-only environments requiring NIST curves) ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)).
  3. **`SecP384r1MLKEM1024`** — P-384 + ML-KEM-1024 (high-security FIPS environments) ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)).
- **Why hybrid?** Security holds as long as *either* classical X25519 *or* ML-KEM-768 remains unbroken—protecting against HNDL today while guarding against any newly discovered flaw in lattice math ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt); [CIRG #1](https://cirg.org/statements/1)).

### Deprecation & Compliance Timelines (NIST IR 8547 vs. NSA CNSA 2.0)

| Framework | Scope | Key Milestones | Algorithm Requirements | Source |
| :--- | :--- | :--- | :--- | :--- |
| **NIST IR 8547** *(Finalized Oct 27, 2026)* | Civilian U.S. Federal agencies (Executive Order 14412 & OMB M-26-15) & commercial industry benchmark | **After 2030:** RSA, ECDSA, EdDSA, DH, ECDH **deprecated**.<br>**After 2035:** Quantum-vulnerable public-key algorithms **disallowed**. | FIPS 203/204/205 (e.g., ML-KEM-768/1024, ML-DSA-65/87) | [NIST IR 8547 Final](https://csrc.nist.gov/pubs/ir/8547/final) |
| **NSA CNSA 2.0** | U.S. National Security Systems (NSS) & Defense Industrial Base | **Jan 1, 2027:** New NSS acquisitions compliant.<br>**2030:** Networking gear & software/firmware signing exclusively CNSA 2.0; legacy non-capable NSS phased out.<br>**2033:** OS, web, cloud, custom apps transitioned.<br>**2035:** Ultimate NSS completion (NSM-10) — *plus Dec 2, 2026 NSA call to accelerate immediately*. | Top parameter sets only: **ML-KEM-1024**, **ML-DSA-87**, **LMS/XMSS** (stateful hash sigs), **AES-256**, **SHA-384 / SHA-512** | `media.defense.gov` CNSA 2.0 CSA/FAQ PDFs (*[Note: direct PDF fetch returned HTTP 403; milestones cross-checked via web search & CISA/NIST]*); [CISA Dec 2 Statement](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) |

---

## 4. Websites: What "PQ Compliant" Means for TLS Today

### Key Exchange vs. Certificates
- **Today (Dec 2026), a "PQ-compliant website" means:** Negotiating **TLS 1.3** with a **hybrid PQ key exchange (`X25519MLKEM768`)**, protecting all session traffic from HNDL ([Cloudflare PQC Support](https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/)).
- **Certificates are still classical (ECDSA/RSA) on the public web today:** Public Web PKI browsers do not yet trust ML-DSA X.509 leaf certs in general availability (see *PQ Certificates* below), and classical cert authentication is *not* vulnerable to HNDL ([Google Security Blog on Quantum-Safe HTTPS](https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/)).

### Browser Support for `X25519MLKEM768`

| Browser / Platform | Minimum Version (Default-On) | Notes | Source |
| :--- | :--- | :--- | :--- |
| **Google Chrome** (Desktop & Android) | **Chrome 131+** (Nov 2024) | Replaced pre-standard `X25519Kyber768` (`0x6399` in Chrome 124–130) with RFC 10024 `X25519MLKEM768` (`0x11EC`). | [Google Security Blog](https://security.googleblog.com/2024/09/a-new-path-for-kyber-on-web.html); [Microsoft PQC Browser Guide](https://techcommunity.microsoft.com/blog/post-quantum-crypto-tech-blog/browsers-and-post-quantum-cryptography/4579454) |
| **Microsoft Edge** | **Edge 131+** | Follows Chromium. | [Microsoft PQC Browser Guide](https://techcommunity.microsoft.com/blog/post-quantum-crypto-tech-blog/browsers-and-post-quantum-cryptography/4579454) |
| **Mozilla Firefox** | **Firefox 132+** (Desktop, Oct 2024); **Firefox 135+** (HTTP/3); **Firefox 145+** (Android) | Enabled by default on TLS 1.3. | [Firefox 132 Release Notes](https://www.firefox.com/en-US/firefox/132.0/releasenotes/); [Microsoft PQC Browser Guide](https://techcommunity.microsoft.com/blog/post-quantum-crypto-tech-blog/browsers-and-post-quantum-cryptography/4579454) |
| **Apple Safari / iOS / macOS** | **iOS 26, iPadOS 26, macOS Tahoe (26), visionOS 26** | System-level TLS 1.3 (`Network.framework` / `URLSession`); automatically covers Safari and Chrome/Firefox on iOS. | [Apple Support HT122756](https://support.apple.com/en-us/122756) |

### Server, Runtime, and Cloud Support

| Stack / Provider | Support Version | On by Default? | Key Details | Source |
| :--- | :--- | :--- | :--- | :--- |
| **OpenSSL** | **OpenSSL 3.5+ LTS** (Apr 8, 2025; LTS to Apr 2030) | **Yes** (default TLS 1.3 group list includes `X25519MLKEM768`) | Native ML-KEM, ML-DSA, SLH-DSA in default provider; no `oqsprovider` needed. Shipped in Debian 13 (Trixie) & Alpine 3.22+. | [OpenSSL 3.5 Release](https://openssl-library.org/post/2025-04-08-openssl-35-final-release/) |
| **nginx** | Any nginx compiled/linked against **OpenSSL 3.5+** (e.g., `nginx:1.30.8-trixie` / `1.31.10-trixie` / `alpine`) | **Yes, ONLY if `ssl_ecdh_curve` is left at default (`auto`)** | **The Hardening Trap:** Legacy configs pinning `ssl_ecdh_curve X25519:prime256v1;` silently **disable** PQ! | [nginx `ngx_http_ssl_module`](https://nginx.org/en/docs/http/ngx_http_ssl_module.html); [NGINX PQ TLS Blog](https://blog.nginx.org/blog/post-quantum-tls-in-nginx-ingress-controller) |
| **Go `crypto/tls`** | **Go 1.24+** (Feb 2025) | **Yes** (`X25519MLKEM768` in default `CurvePreferences`) | Go 1.24 added `crypto/mlkem` + default PQ TLS; **Go 1.27** adds `crypto/mldsa` + `crypto/x509` & `crypto/tls` ML-DSA sigs. | [Go 1.24 Release Notes](https://go.dev/doc/go1.24); [Go 1.27 Release Notes](https://go.dev/doc/go1.27) |
| **Caddy** | **Caddy v2.10.0+** (built on Go 1.24+) | **Yes** | Zero config required; if overriding curves, set `curves x25519mlkem768 x25519 secp256r1`. | [Caddy v2.10.0 Release](https://github.com/caddyserver/caddy/releases/tag/v2.10.0) |
| **Node.js** | **Node 22.20+** and **Node 24.5+** (bundles OpenSSL 3.5+) | **Yes** (for both HTTPS servers & `tls.connect` clients) | Inspect negotiated group via `socket.getEphemeralKeyInfo()`. ML-DSA `node:crypto` API added in **Node 24.7.0**. | [Node.js 24.7.0 Release](https://nodejs.org/en/blog/release/v24.7.0) |
| **Cloudflare** | All plans | **Yes** (viewer-to-edge TLS 1.3 & HTTP/3 automatic) | Also probes & negotiates `X25519MLKEM768` edge-to-origin when origin supports it. | [Cloudflare PQC Support](https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/) |
| **AWS CloudFront** | All distributions (since Sept 2025) | **Yes** (automatic across all existing TLS security policies) | Negotiates `X25519MLKEM768` and `SecP256r1MLKEM768` on viewer-to-edge TLS 1.3. | [AWS CloudFront PQ Announcement](https://aws.amazon.com/about-aws/whats-new/2025/09/amazon-cloudfront-TLS-policy-post-quantum-support/) |
| **AWS ALB / NLB** | Listeners using `-PQ-` policies | **Console new listeners: Yes. Existing listeners & IaC (Terraform/CDK/CLI): NO (Opt-in!)** | Explicitly set `ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09` (or `ELBSecurityPolicy-TLS13-1-3-PQ-2025-09` / FIPS variants). Supports `X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`. | [AWS ALB SSL Policies](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/describe-ssl-policies.html); [AWS NLB SSL Policies](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/describe-ssl-policies.html) |

### Exact `nginx` Configuration Lines
With nginx linked against **OpenSSL 3.5+** ([nginx `ngx_http_ssl_module`](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)):

```nginx
# Option 1 (Preferred): explicit group preference list with hybrid PQ first
ssl_protocols TLSv1.2 TLSv1.3;   # (or TLSv1.3 only; PQ only runs on TLS 1.3)
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;

# Option 2: using OpenSSL's ssl_conf_command directly
ssl_conf_command Groups X25519MLKEM768:X25519:prime256v1;

# Option 3: omit ssl_ecdh_curve (or set `ssl_ecdh_curve auto;`) to inherit OpenSSL 3.5 defaults
```

### Is It Config-Only?
- **If you are behind Cloudflare or AWS CloudFront:** Viewer-to-edge is already **zero-config** (though edge-to-origin still needs a PQ-capable origin) ([Cloudflare PQC](https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/); [AWS CloudFront](https://aws.amazon.com/about-aws/whats-new/2025/09/amazon-cloudfront-TLS-policy-post-quantum-support/)).
- **If you self-host (nginx, HAProxy, Apache, Node, Go):** It is **NOT config-only** if your OS/container still ships OpenSSL 3.0–3.4 (e.g., Debian 12 Bookworm, Ubuntu 22.04/24.04 default OpenSSL 3.0, older Alpine). You must first upgrade to an **OpenSSL 3.5+** base image/runtime (or Go 1.24+ / Caddy 2.10+). Once upgraded, it *is* config-only (often just deleting a stale `ssl_ecdh_curve` override and ensuring TLS 1.3 is enabled).
- **Middlebox caveat:** `X25519MLKEM768` adds ~1,216 bytes to the TLS `ClientHello`, pushing it past a single ~1,500-byte Ethernet MTU packet ([RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.txt)). Broken enterprise firewalls/DPI middleboxes that assume ClientHello fits in one TCP packet can drop connections—worth testing on corporate networks.

### Status of Post-Quantum Certificates (ML-DSA Certs & Merkle Tree Certificates)
- **Why naive ML-DSA X.509 certificates break the web:** An ML-DSA-44 signature is **2,420 bytes** (vs. 64 bytes for ECDSA P-256) and its public key is **1,312 bytes** ([NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)). Putting ML-DSA leaf + intermediate + root signatures plus Certificate Transparency SCTs into a standard X.509 TLS handshake bloats handshakes past **10–15 KB**, adding extra TCP round trips and breaking constrained/mobile connections ([Google Security Blog](https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/); [Let's Encrypt PQ Certs](https://letsencrypt.org/2026/06/03/pq-certs)).
- **The Web PKI solution — Merkle Tree Certificates (MTCs):**
  - Being standardized in the IETF **PLANTS** working group ([`draft-ietf-plants-merkle-tree-certs`](https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs/), evolved from [`draft-davidben-tls-merkle-tree-certs`](https://datatracker.ietf.org/doc/draft-davidben-tls-merkle-tree-certs/)).
  - Instead of signing every leaf certificate individually with a bulky ML-DSA signature, a CA appends millions of certificates into a **Merkle tree** and signs a single tree head ("landmark") with ML-DSA. During TLS, the server sends a compact **hash inclusion proof** (<1 KB) instead of multi-KB PQ signature chains ([Cloudflare MTCs](https://blog.cloudflare.com/pq-ca-with-mtcs)).
- **Rollout status (as of Dec 2026):**
  - **Chrome + Cloudflare:** Completed a live MTC pilot in Chrome showing handshake overhead staying compact (even slightly faster median handshakes); Chrome is building a **Quantum-resistant Root Store** ([Google Security Blog](https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/); [Cloudflare MTCs](https://blog.cloudflare.com/pq-ca-with-mtcs)).
  - **Cloudflare CA:** Building its own public CA to issue free MTCs starting **early 2027** under *Project Quantum Leap* ([Cloudflare Project Quantum Leap](https://blog.cloudflare.com/project-quantum-leap)).
  - **Let's Encrypt:** Officially committed to MTCs with ML-DSA and targeting **general availability in early February 2027** (pending root program/browser coordination) ([Let's Encrypt, Dec 3, 2026](https://letsencrypt.org/2026/12/03/crypto-algorithms); [Let's Encrypt, June 3, 2026](https://letsencrypt.org/2026/06/03/pq-certs)).
  - **Private PKI / mTLS:** Organizations running internal CAs can already issue direct ML-DSA X.509 certificates today using OpenSSL 3.5+, Go 1.27 (`crypto/x509` + `crypto/tls`), or Bouncy Castle / JDK 24 ([Go 1.27](https://go.dev/doc/go1.27); [OpenSSL 3.5](https://openssl-library.org/post/2025-04-08-openssl-35-final-release/)).

---

## 5. How to Verify a Site's Post-Quantum Compliance

| Tool | What It Checks | Command / How to Use | Expected PQ Output | Source |
| :--- | :--- | :--- | :--- | :--- |
| **Cloudflare PQ Test Page** | Your browser's live PQ negotiation (HTTP/2 & HTTP/3) | Visit `https://pq.cloudflareresearch.com/` | Displays negotiated PQ hybrid group (`X25519MLKEM768`) over TCP and QUIC | [pq.cloudflareresearch.com](https://pq.cloudflareresearch.com/) |
| **Cloudflare Radar** | Global PQ TLS adoption telemetry (~73% of human web traffic reported in late 2026) | Visit Cloudflare Radar Adoption & Usage (`https://radar.cloudflare.com/adoption-and-usage`) *(HTTP 403 to automated bots; browser-accessible)* | Global PQ key agreement share charts | [Cloudflare PQC Docs](https://developers.cloudflare.com/ssl/post-quantum-cryptography/); [Cloudflare Project Quantum Leap](https://blog.cloudflare.com/project-quantum-leap) |
| **Chrome DevTools (Security Tab)** | Active key exchange for any visited site | Open DevTools (`Cmd+Opt+I` / `F12`) $\rightarrow$ **Security** tab $\rightarrow$ Connection section | Shows `TLS 1.3, X25519MLKEM768, and AES_128_GCM` (or `CHACHA20_POLY1305`) | [Chrome DevTools Security Docs](https://developer.chrome.com/docs/devtools/security) |
| **`openssl s_client`** *(requires OpenSSL 3.5+)* | Forces & confirms server acceptance of `X25519MLKEM768` | `openssl s_client -connect example.com:443 -servername example.com -groups X25519MLKEM768 -brief </dev/null` | `Negotiated TLS1.3 group: X25519MLKEM768` (classical-only servers fail handshake with `handshake failure` when forced) | [OpenSSL 3.5 Release](https://openssl-library.org/post/2025-04-08-openssl-35-final-release/) |
| **Qualys SSL Labs** | Deep public-server audit including PQC groups | Enter domain at `https://www.ssllabs.com/ssltest/` | Lists **PQC Key Exchange** / **Supported PQC Groups** (`X25519MLKEM768`, `SecP256r1MLKEM768`) | [Qualys SSL Labs](https://www.ssllabs.com/ssltest/) |
| **`curl`** *(built with OpenSSL 3.5+ or BoringSSL)* | CLI handshake verification | `curl -v --curves X25519MLKEM768 https://example.com` (note: stock macOS `/usr/bin/curl` uses LibreSSL—use Homebrew curl w/ OpenSSL 3.5 or Docker) | Verbose TLSv1.3 log shows key exchange / succeeds when restricted to `X25519MLKEM768` | [curl manpage (`--curves`)](https://curl.se/docs/manpage.html) |
| **macOS `nscurl`** *(macOS Tahoe 26+)* | Native Apple TLS stack diagnostic | `nscurl --tls-diagnostics https://example.com` | `Negotiated TLS key exchange group (name): X25519MLKEM768` | [Apple Support HT122756](https://support.apple.com/en-us/122756) |
| **`testssl.sh`** | Full CLI cipher & group audit | `./testssl.sh example.com` | Enumerates supported key exchange groups including hybrid PQ groups | [testssl.sh](https://testssl.sh/) |
| **Node.js `node:tls`** *(Node 22.20+ / 24.5+)* | Programmatic check in scripts/CI | `socket.getEphemeralKeyInfo()` inside `tls.connect(...)` | `{ type: 'TLSGroup', name: 'X25519MLKEM768', ... }` | [Node.js 24.7.0 Release](https://nodejs.org/en/blog/release/v24.7.0) |

*Note on other scanners (`tlsx`, `sslyze`, `nmap`):* Not individually verified for exact `X25519MLKEM768` flag syntax in this pass (`[Unverified]`—stick to `openssl s_client`, Chrome DevTools, `nscurl`, SSL Labs, `pq.cloudflareresearch.com`, and `testssl.sh` for the video).

---

## 6. Tokens (JWT & JWE) and Passwords

### Replacing RS256-Signed JWTs with Post-Quantum ML-DSA

#### Standards (IETF JOSE / COSE)
- **Pure ML-DSA — Published as RFC 9964 (May 2026):** *ML-DSA for JSON Object Signing and Encryption (JOSE) and CBOR Object Signing and Encryption (COSE)* ([RFC 9964](https://www.rfc-editor.org/info/rfc9964/)).
  - Standard `alg` header names: **`ML-DSA-44`**, **`ML-DSA-65`**, **`ML-DSA-87`** ([RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.txt)).
  - Introduces a new JWK key type **`"kty": "AKP"`** (*Algorithm Key Pair*) with `"alg"`, `"pub"`, and `"priv"` fields, plus AKP JWK thumbprints ([RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.txt)):
    ```json
    {
      "kty": "AKP",
      "alg": "ML-DSA-65",
      "kid": "...",
      "pub": "<base64url public key>",
      "priv": "<base64url 32-byte seed>"
    }
    ```
  - Note: RFC 9964 intentionally specifies pure ML-DSA (not `HashML-DSA`) ([RFC 9964 §7.2](https://www.rfc-editor.org/rfc/rfc9964.txt)).
- **Hybrid Composite Signatures (ML-DSA + ECDSA/EdDSA):** Active IETF Working Group draft [`draft-ietf-jose-pq-composite-sigs`](https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs/) (revision `-07` as of Dec 2026) for environments requiring simultaneous classical + PQ signatures.

#### Library Support Today (Dec 2026)

| Ecosystem | Library / Runtime | Exact Version | Support Details | Source |
| :--- | :--- | :--- | :--- | :--- |
| **Node.js (Core)** | `node:crypto` & WebCrypto `crypto.subtle` | **Node.js v24.7.0+** (Aug 2025; current LTS/Current: `24.23.0`, `26.14.0`) | Native `generateKeyPairSync('ml-dsa-44'\|'65'\|'87')`, `sign(null, msg, privKey)`, `verify(null, msg, pubKey, sig)`, plus `crypto.encapsulate`/`decapsulate` for ML-KEM. | [Node.js 24.7.0 Release](https://nodejs.org/en/blog/release/v24.7.0) |
| **Node.js (JWT)** | `jose` (`panva/jose`) | **v6.1.0+** (Aug 2025; latest **v6.3.1** Dec 2026) | Full RFC 9964 `ML-DSA-44`/`65`/`87`, `AKP` JWKs & thumbprints via WebCrypto. | [panva/jose CHANGELOG](https://github.com/panva/jose/blob/main/CHANGELOG.md) |
| **Go (Stdlib)** | `crypto/mldsa` | **Go 1.27+** (2026) | Native FIPS 204 stdlib package (`MLDSA44/65/87`) + `crypto/x509` & `crypto/tls` ML-DSA support. (`crypto/mlkem` landed earlier in Go 1.24.) | [Go 1.27 Release Notes](https://go.dev/doc/go1.27) |
| **Go (3rd-party)** | Cloudflare `circl` | Rolling (`github.com/cloudflare/circl`) | Production-grade ML-DSA, ML-KEM, SLH-DSA, and hybrid schemes (works on older Go versions too). | [cloudflare/circl](https://github.com/cloudflare/circl) |
| **Python** | `liboqs-python` / `pqcrypto` | `liboqs-python` 0.14+ / `pqcrypto` on PyPI | `oqs.Signature("ML-DSA-65")` wrapping C `liboqs`; `pqcrypto` provides Python bindings. *(Note: Native ML-DSA in `pyca/cryptography` exact version was not directly verified—mark `[Unverified]` before claiming.)* | [open-quantum-safe/liboqs-python](https://github.com/open-quantum-safe/liboqs-python); [PyPI `pqcrypto`](https://pypi.org/project/pqcrypto/) |
| **Java (JDK)** | OpenJDK `SUN` provider | **JDK 24+** | **JEP 497** (native ML-DSA) and **JEP 496** (native ML-KEM) built into the standard library (`Signature.getInstance("ML-DSA")`). | [OpenJDK JEP 497](https://openjdk.org/jeps/497); [OpenJDK JEP 496](https://openjdk.org/jeps/496) |
| **Java (3rd-party)** | Bouncy Castle Java | **v1.79+** (up to v1.87+ in 2026) | Full ML-DSA, ML-KEM, SLH-DSA, PKCS#8/X.509 & `keytool` support for older JDKs. | [Bouncy Castle Java](https://www.bouncycastle.org/download/bouncy-castle-java/) |

#### Token Size Impact (Great Visual Chart for the Video!)
All raw sizes from [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) (Base64url adds ~33.3% overhead: $\lceil 4n/3 \rceil$; assuming a ~180-byte Base64url header+payload):

| JWT `alg` | Security Level | Public Key | Raw Signature | Base64url Signature | Approx. Total JWT Size | Fits in 4 KB Cookie? |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: |
| **`ES256`** *(classical)* | 128-bit classical (0 PQ) | 64 B | 64 B | 86 chars | **~270 B** | Yes |
| **`RS256`** *(classical, RSA-2048)* | 112-bit classical (0 PQ) | 256 B | 256 B | 342 chars | **~525 B** | Yes |
| **`ML-DSA-44`** | NIST Cat 2 | 1,312 B | **2,420 B** | 3,227 chars | **~3.4 KB** | Barely |
| **`ML-DSA-65`** | NIST Cat 3 | 1,952 B | **3,309 B** | 4,412 chars | **~4.6 KB** | **NO (>4 KB)** |
| **`ML-DSA-87`** | NIST Cat 5 (CNSA 2.0) | 2,592 B | **4,627 B** | 6,170 chars | **~6.4 KB** | **NO (>4 KB)** |

- **Practical engineering impact:**
  - **Cookies break first:** Browsers enforce a **4,096-byte** per-cookie limit (`RFC 6265`), so `ML-DSA-65` and `ML-DSA-87` JWTs **cannot** be stored in a single HTTP cookie—use opaque server-side session IDs for browser cookies instead!
  - **Proxy header limits:** `Authorization: Bearer <token>` with `ML-DSA-65`/`87` plus other headers can trip default 4 KB–8 KB proxy header buffers; raise `large_client_header_buffers` in nginx (e.g., `4 16k;`) when adopting ML-DSA JWTs.

### Encrypted Tokens (JWE): RSA-OAEP vs. ML-KEM / HPKE
- **Why RSA-OAEP JWEs are urgent:** Unlike *signed* JWTs (JWS), an *encrypted* token (JWE) using `RSA-OAEP` or `RSA-OAEP-256` **is vulnerable to HNDL** if tokens are captured in transit or archived in logs.
- **IETF Replacement Path:** Rather than bolting standalone KEMs onto legacy JWE key-wrapping, the JOSE Working Group converged on **HPKE (Hybrid Public Key Encryption, RFC 9180)** for JWE:
  - Core framework: [`draft-ietf-jose-hpke-encrypt`](https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-encrypt/) (rev `-22` as of Dec 2026).
  - Post-quantum & PQ/T hybrid KEM registrations: [`draft-ietf-jose-hpke-pq-pqt`](https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-pq-pqt/) (rev `-02` as of Dec 2026) — defines pure `ML-KEM-768`, `ML-KEM-1024`, and PQ/T hybrids (such as `X25519MLKEM768`) inside JOSE HPKE; explicitly omits `ML-KEM-512` to maintain a stronger security margin. *(Earlier `draft-ietf-jose-pqc-kem` work shifted to COSE as `draft-ietf-cose-pqc-kem` while JOSE standardized on HPKE.)*
- **Note:** If you only need server-to-self encrypted cookies/tokens (symmetric JWE with `dir` + `A256GCM`), you do not need asymmetric RSA-OAEP or ML-KEM at all—**AES-256-GCM** is already quantum-resistant!

### Passwords & Symmetric Crypto: Grover's Algorithm Clarified
- **Password hashing (`Argon2id`, `bcrypt`, `scrypt`, `PBKDF2`) is NOT broken by quantum computers:**
  - Shor's algorithm does **not** apply to hash functions or symmetric ciphers.
  - **Grover's algorithm** ([Grover, 1996, arXiv:quant-ph/9605043](https://arxiv.org/abs/quant-ph/9605043)) provides at most a **quadratic speedup** ($O(\sqrt{N})$ instead of $O(N)$) on unstructured brute-force search—theoretically halving effective symmetric key / preimage bit-strength.
  - In practice, memory-hard sequential KDFs like **Argon2id** ([RFC 9106](https://www.rfc-editor.org/info/rfc9106/)) and `bcrypt` are even *more* resistant to Grover because Grover cannot be efficiently parallelized without losing its speedup, and evaluating Argon2id inside a quantum circuit requires massive fault-tolerant qRAM and circuit depth. Human-chosen weak passwords remain a classical threat, not a quantum one.
- **Symmetric & Hash Recommendations:**
  - **AES-256** (retains 128-bit effective security under Grover; required by CNSA 2.0 and recommended by NIST for long-term confidentiality) ([NIST PQC Project](https://csrc.nist.gov/projects/post-quantum-cryptography)).
  - **SHA-384 or SHA-512** (recommended over SHA-256 for high-security/CNSA 2.0 compliance and 192–256-bit quantum preimage/collision margins) ([NIST FIPS 205 / PQC](https://csrc.nist.gov/pubs/fips/205/final)).

---

## 7. Practical Demo Plan (Reproducible on a Mac — Apple Silicon & Intel)

### Architecture Overview
Run two side-by-side stacks locally via Docker Compose—all using verified **official multi-arch (`linux/arm64` + `linux/amd64`) Docker Hub images** as of Dec 2026 ([Docker Official Images: `nginx`](https://github.com/docker-library/official-images/blob/master/library/nginx), [`node`](https://github.com/docker-library/official-images/blob/master/library/node), [`caddy`](https://github.com/docker-library/official-images/blob/master/library/caddy)):

| Component | Site A: **Non-Compliant** (`https://localhost:8443`) | Site B: **PQ-Compliant** (`https://localhost:9443`) |
| :--- | :--- | :--- |
| **Reverse Proxy Image** | `nginx:1.27.5-bookworm` *(Debian 12 Bookworm $\rightarrow$ **OpenSSL 3.0.x**, classical-only)* — **OR** `nginx:1.30.8-trixie` with explicit `ssl_ecdh_curve X25519:prime256v1;` to demo the "hardening trap" | **`nginx:1.30.8-trixie`** (stable) or **`nginx:1.31.10-trixie`** (mainline) — *Debian 13 Trixie $\rightarrow$ **OpenSSL 3.5 LTS*** *(bonus zero-config alternative: **`caddy:2.11.9-alpine`** built on Go 1.24+)* |
| **TLS Key Exchange** | Classical `X25519` / `prime256v1` only | Hybrid PQ **`X25519MLKEM768`** (RFC 10024) with classical fallback |
| **API / Token Service** | **`node:24.23.0-trixie-slim`** (or `node:26.14.0-trixie-slim`) + `jose@6.3.1` | **`node:24.23.0-trixie-slim`** (or `node:26.14.0-trixie-slim`) + `jose@6.3.1` |
| **JWT Signing Algorithm** | Classical **`RS256`** (RSA-2048, ~525 B token) | Post-Quantum **`ML-DSA-65`** (RFC 9964, `"kty": "AKP"`, ~4.6 KB token) |

*(Note: Verify `nginx:1.27.5-bookworm` availability on Docker Hub before recording—it is an archived historical tag from the Debian 12 Bookworm era; if you want only current maintained tags, using `nginx:1.30.8-trixie` for **both** containers and contrasting `ssl_ecdh_curve X25519:prime256v1;` vs `ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;` is 100% bulletproof and visually proves the real-world hardening trap!)*

### Exact `nginx` Configs for the Demo

**`site-a-legacy.conf` (Non-Compliant):**
```nginx
server {
    listen 443 ssl;
    server_name legacy.local;
    ssl_certificate     /etc/nginx/certs/cert.pem;
    ssl_certificate_key /etc/nginx/certs/key.pem;
    ssl_protocols       TLSv1.3;
    ssl_ecdh_curve      X25519:prime256v1;   # Classical only — blocks PQ!

    location / {
        proxy_pass http://api-legacy:3000;
    }
}
```

**`site-b-pq.conf` (PQ-Compliant):**
```nginx
server {
    listen 443 ssl;
    server_name pq.local;
    ssl_certificate     /etc/nginx/certs/cert.pem;
    ssl_certificate_key /etc/nginx/certs/key.pem;
    ssl_protocols       TLSv1.3;
    ssl_ecdh_curve      X25519MLKEM768:X25519:prime256v1;  # Hybrid PQ first
    large_client_header_buffers 4 16k;                     # Room for ~4.6 KB ML-DSA-65 Bearer JWT

    location / {
        proxy_pass http://api-pq:3000;
    }
}
```

### Node.js ML-DSA-65 JWT Snippet (`node:24.23.0-trixie-slim` + `jose@6.3.1`)
```js
// Requires Node.js >= 24.7.0 (native WebCrypto ML-DSA) and jose >= 6.1.0 (RFC 9964)
import { generateKeyPair, exportJWK, SignJWT, jwtVerify } from 'jose';

const { publicKey, privateKey } = await generateKeyPair('ML-DSA-65');
const publicJwk = await exportJWK(publicKey); // { kty: "AKP", alg: "ML-DSA-65", pub: "..." }

const jwt = await new SignJWT({ sub: 'user-123', role: 'admin' })
  .setProtectedHeader({ alg: 'ML-DSA-65', typ: 'JWT' })
  .setIssuedAt()
  .setExpirationTime('15m')
  .sign(privateKey);

console.log('ML-DSA-65 JWT length (bytes):', Buffer.byteLength(jwt)); // ~4,600 bytes
const { payload, protectedHeader } = await jwtVerify(jwt, publicKey, {
  algorithms: ['ML-DSA-65'],
});
```

### Step-by-Step Verification Beats on a Mac (No Local OpenSSL Upgrade Needed!)
Because macOS ships LibreSSL in `/usr/bin/openssl`, run the OpenSSL 3.5 client **from inside the `nginx:1.30.8-trixie` container** (or `docker exec`) so the demo is 100% reproducible on any Mac:

1. **Confirm OpenSSL 3.5 inside the container:**
   ```bash
   docker run --rm nginx:1.30.8-trixie openssl version
   # Expected: OpenSSL 3.5.x ...
   ```
2. **Test Site A (Non-Compliant) with forced PQ group — FAILS:**
   ```bash
   docker run --rm --network host nginx:1.30.8-trixie \
     openssl s_client -connect 127.0.0.1:8443 -groups X25519MLKEM768 -brief </dev/null
   # Expected: handshake failure (no shared PQ group); default handshake falls back to X25519
   ```
3. **Test Site B (PQ-Compliant) with forced PQ group — PASSES:**
   ```bash
   docker run --rm --network host nginx:1.30.8-trixie \
     openssl s_client -connect 127.0.0.1:9443 -groups X25519MLKEM768 -brief </dev/null
   # Expected: Negotiated TLS1.3 group: X25519MLKEM768
   ```
4. **Visual Browser Proof (Chrome 131+ on Mac):**
   - Generate local trusted certs with `mkcert` (`legacy.local`, `pq.local` mapped in `/etc/hosts` to `127.0.0.1`).
   - Open both in Chrome $\rightarrow$ DevTools $\rightarrow$ **Security** tab:
     - `legacy.local:8443` $\rightarrow$ **`X25519`**
     - `pq.local:9443` $\rightarrow$ **`X25519MLKEM768`**
   - *(Bonus on macOS Tahoe 26+:)* Run `nscurl --tls-diagnostics https://pq.local:9443` directly in Terminal!
5. **Token Size & Header Comparison:**
   - `curl -k https://localhost:8443/token` (`RS256`, ~525 bytes, ~1.5 lines in terminal) vs.
   - `curl -k https://localhost:9443/token` (`ML-DSA-65`, ~4,600 bytes—visibly fills half the screen—plus `/jwks.json` showing `"kty": "AKP"` from RFC 9964).
   - Call `/protected` with `Authorization: Bearer <ml-dsa-jwt>` to show end-to-end verification through PQ nginx!
