# How to be post-quantum compliant

A small, dependency-free Node demo for the video. Run two copies of one app to separate TLS key exchange from JWT signatures. The name is a video topic, not a claim of regulatory certification. Requirements depend on the policy and system you are migrating.

Tested locally on macOS with Node 26.13.1 and its bundled OpenSSL 4.1.1. See [VERIFY.md](VERIFY.md) for the actual output. The system `/usr/bin/openssl` is LibreSSL and is used only to make an ordinary development certificate. It cannot run the PQ TLS checks. No Docker, mkcert, global installs or npm dependencies are needed.

| Part | Classical | Post-quantum |
| --- | --- | --- |
| HTTPS app | https://localhost:8443 | https://localhost:9443 |
| TLS 1.3 groups | X25519, P-256 | X25519MLKEM768 first, then classical fallback |
| JWT | RS256, RSA-2048 | ML-DSA-65, RFC 9964 AKP JWK |
| Measured token size | 548 bytes | 4,628 bytes, too large for one 4,096-byte cookie |

`X25519MLKEM768` combines classical X25519 with ML-KEM-768. A PQ-capable config can still negotiate a classical group with another client. Check the actual connection. Both demo sites retain a classical RSA certificate. Hybrid key exchange protects session confidentiality against harvest-now-decrypt-later attacks; it does not make certificate authentication post-quantum.

## Run

```sh
npm run certs
npm run legacy  # terminal 1
npm run pq      # terminal 2
```

Open the two URLs. The certificate is self-signed and expires after seven days. Your browser will show a development certificate warning. No trust store changes are made. Use this exception only for this localhost demo. `npm run certs` replaces the local certificate; restart servers afterward.

The page tries `req.socket.getEphemeralKeyInfo()`. On this Node version it returns no group on server sockets, so the page states that limitation. The client check below reports the negotiated group. The page never labels the configured group list as proof of negotiation.

```sh
npm run check -- localhost:8443
npm run check -- localhost:9443
npm run check:pq-only -- localhost:8443  # expected failure, exit 1
npm run check:pq-only -- localhost:9443  # success, hybrid PQ group
npm run tokens
```

The Node client trusts only the generated local certificate for localhost and loopback targets. Public targets use normal CA validation. An explicit `--insecure` option is available for diagnostic use. Both servers bind to IPv4 loopback, so use `localhost` or `127.0.0.1`, not `[::1]`.

Fetch and verify a token with the app. Run once for each port:

```sh
PORT=9443
TOKEN=$(curl --silent --show-error --cacert certs/cert.pem "https://localhost:$PORT/token" | node -e 'let s="";process.stdin.on("data",d=>s+=d);process.stdin.on("end",()=>process.stdout.write(JSON.parse(s).token))')
curl --cacert certs/cert.pem "https://localhost:$PORT/jwks.json"
curl --cacert certs/cert.pem -H "Authorization: Bearer $TOKEN" "https://localhost:$PORT/protected"
```

`/token` returns JSON containing `token` and `alg`. `/jwks.json` contains public keys only. `/protected` pins the configured algorithm and checks the signature, issuer, audience and expiration. Demo signing keys live in memory and rotate on restart. The issuer endpoint intentionally has no login and always issues a sample viewer identity. Do not deploy it as an authentication service. The JWT helper implements only the narrow compact-JWS profile used here, not a general JOSE library.

To reproduce the automated checks and rewrite VERIFY.md:

```sh
# Stop any manually started servers first.
npm run verify
```

This starts both sites, checks normal and forced-PQ connections, verifies tokens using keys fetched from JWKS, rejects altered and cross-site tokens, runs all standalone scripts, confirms TLS 1.2 is rejected, and stops both servers in a finally block. Stop manual servers with Ctrl+C.

## Files and recording order

1. Open [DIFF.md](DIFF.md). Show the classical group pin, then the hybrid group added first. The shared app makes the configuration change easy to see.
2. Start both sites. Open Chrome DevTools Security for each. Explain why a classical certificate is separate from hybrid key exchange.
3. Run the four client checks above. The forced-PQ connection fails on port 8443 and succeeds on 9443. Show `X25519` versus `X25519MLKEM768`.
4. Compare `/token` and `/jwks.json`, then call `/protected`. Show `kty: RSA` versus `kty: AKP`. Run `node tokens/rs256-vs-mldsa.mjs` to show the cookie and header impact. Budget larger headers through the entire proxy chain, or use an opaque session cookie.
5. Run `node tokens/encrypt-rsa-oaep-vs-mlkem.mjs`. RSA-OAEP directly encrypts a short secret. ML-KEM establishes a shared secret; HKDF-SHA384 derives an AES-256-GCM key. The printed total includes the encapsulation, salt, nonce, tag and ciphertext. This teaching envelope is neither HPKE nor JWE. It provides no sender authentication. JOSE migration for encrypted tokens is being specified in HPKE drafts. Symmetric encryption for server-only tokens can use AES-256-GCM without RSA or a KEM.
6. Run `node tokens/passwords.mjs`. Shor's algorithm attacks RSA and elliptic curves, not password hashing. Retain salted, cost-tuned password KDFs. Grover's theoretical speedup does not remove password entropy requirements. AES-256 and SHA-384 are separate symmetric/hash choices; SHA-384 alone is not a password hash.
7. Show the nginx reference configs, then check a public site. End with an inventory of TLS termination points, long-lived encrypted data, signing keys, clients and proxy limits. Passing one handshake does not establish organization-wide compliance.

## nginx reference, untested here

[nginx/legacy.conf](nginx/legacy.conf) pins classical groups. [nginx/pq.conf](nginx/pq.conf) puts the hybrid group first and sets `large_client_header_buffers 4 16k`. Both use HTTPS upstreams to the corresponding Node app, and validate the generated certificate. The backend connection is separate from the browser connection, so the Node page describes its backend socket when proxied.

The supplied [compose file](nginx/docker-compose.yml) uses the requested `nginx:1.30.8-trixie` image. Image availability, its OpenSSL linkage and Docker networking were not tested on this machine. It requires nginx linked against OpenSSL 3.5 or newer. Do not treat the image tag alone as proof.

For Docker Desktop on macOS, start the two Node apps with `DEMO_BIND_HOST=0.0.0.0 npm run legacy` and `DEMO_BIND_HOST=0.0.0.0 npm run pq`, so containers can reach `host.docker.internal`. That exposes the demo on host interfaces while running; stop it after the recording. Then:

```sh
docker compose -f nginx/docker-compose.yml up -d
docker compose -f nginx/docker-compose.yml exec pq openssl version
npm run check:pq-only -- localhost:10443  # expected failure
npm run check:pq-only -- localhost:11443  # expected success
docker compose -f nginx/docker-compose.yml down
```

Host gateway behavior varies outside Docker Desktop. The Node-only path above is the verified demo. Increased proxy buffers permit larger JWT headers but do not change browser cookie limits.

## Check a public site

- **Chrome DevTools:** open a site, open DevTools, then Security (or Privacy and security > Security). Inspect the main origin connection details for TLS 1.3 and `X25519MLKEM768`. A certificate's RSA/ECDSA label does not identify the key exchange. See [Chrome's panel documentation](https://developer.chrome.com/docs/devtools/security).
- **Browser capability:** visit [pq.cloudflareresearch.com](https://pq.cloudflareresearch.com/). This checks that browser's connection to Cloudflare, not an arbitrary site's origin.
- **Server survey:** use [SSL Labs](https://www.ssllabs.com/ssltest/), then inspect supported groups and handshake results. Supported groups alone do not prove your browser selected one.
- **Node:** `npm run check -- example.com:443` and `npm run check:pq-only -- example.com:443`. The latter proves support for that offered group on that TLS endpoint. A CDN result describes the edge, not its origin connection.
- **OpenSSL 3.5+:** the Node script prints equivalent commands. For example:

```sh
openssl version
openssl s_client -connect example.com:443 -servername example.com -tls1_3 -groups X25519MLKEM768 -brief </dev/null
```

Look for the negotiated hybrid group. Check certificate verification separately; `s_client` is diagnostic and does not fail on certificate errors by default. The macOS bundled LibreSSL will reject the group name; use the Node script here instead.

- **macOS 26:** `nscurl --tls-diagnostics https://example.com` can show Apple TLS diagnostics. Available fields vary by OS build. Confirm the negotiated group if reported; an ATS pass alone is not proof of PQ negotiation.

## Standards and sources

- [RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.html): ML-DSA JOSE algorithm names and AKP JWK encoding.
- [Node TLS documentation](https://nodejs.org/api/tls.html): `ecdhCurve`, TLS versions and `getEphemeralKeyInfo` (client sockets).
- [JOSE HPKE encryption draft](https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-encrypt/) and [PQ/PQT HPKE draft](https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-pq-pqt/): evolving encrypted-token work.
- [nginx SSL module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html): group configuration. [Cloudflare PQ guidance](https://developers.cloudflare.com/ssl/post-quantum-cryptography/): edge and origin considerations.

The supplied RESEARCH.md is a broader dated research brief. This demo reports only behavior measured locally and labels reference paths that were not executed.
