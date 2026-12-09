# Local verification

Run: 2026-12-09T06:30:49.851Z

Node v26.13.1; OpenSSL 4.1.1; darwin arm64.

These are actual captured results. No Docker or global tools were installed.

## site-legacy/server.mjs

```text
Classical: https://localhost:8443 | X25519:P-256 | RS256
```

## site-pq/server.mjs

```text
Post-quantum: https://localhost:9443 | X25519MLKEM768:X25519:P-256 | ML-DSA-65
```

## node scripts/check-tls.mjs localhost:8443

```text
Target: localhost:8443; offered groups: X25519MLKEM768:X25519:P-256
OpenSSL 3.5+: openssl s_client -connect localhost:8443 -servername localhost -tls1_3 -groups X25519MLKEM768:X25519:P-256 -brief </dev/null
Trust: local demo certs/cert.pem
PASS: TLSv1.3; negotiated group: X25519

Exit 0; expected 0: PASS
```

## node scripts/check-tls.mjs localhost:8443 --pq-only

```text
Target: localhost:8443; offered groups: X25519MLKEM768
OpenSSL 3.5+: openssl s_client -connect localhost:8443 -servername localhost -tls1_3 -groups X25519MLKEM768 -brief </dev/null
Trust: local demo certs/cert.pem
FAIL: ERR_SSL_TLS_ALERT_HANDSHAKE_FAILURE 80D7450402000000:error:0A000410:SSL routines:ssl3_read_bytes:tls alert handshake failure:ssl/record/rec_layer_s3.c:921:SSL alert number 40


Exit 1; expected 1: PASS
```

## HTTPS endpoints on 8443

```text
GET /: 200
Unavailable on this server socket. Run the TLS client check or inspect Chrome DevTools Security.
GET /token: RS256, 548 B
GET /jwks.json: RSA, no private fields
GET /protected with valid token: 200, verified
Independent verification with fetched JWKS: PASS
Tampered, missing and cross-site tokens: 401
Unknown route: 404
```

## node scripts/check-tls.mjs localhost:9443

```text
Target: localhost:9443; offered groups: X25519MLKEM768:X25519:P-256
OpenSSL 3.5+: openssl s_client -connect localhost:9443 -servername localhost -tls1_3 -groups X25519MLKEM768:X25519:P-256 -brief </dev/null
Trust: local demo certs/cert.pem
PASS: TLSv1.3; negotiated group: X25519MLKEM768

Exit 0; expected 0: PASS
```

## node scripts/check-tls.mjs localhost:9443 --pq-only

```text
Target: localhost:9443; offered groups: X25519MLKEM768
OpenSSL 3.5+: openssl s_client -connect localhost:9443 -servername localhost -tls1_3 -groups X25519MLKEM768 -brief </dev/null
Trust: local demo certs/cert.pem
PASS: TLSv1.3; negotiated group: X25519MLKEM768

Exit 0; expected 0: PASS
```

## HTTPS endpoints on 9443

```text
GET /: 200
Unavailable on this server socket. Run the TLS client check or inspect Chrome DevTools Security.
GET /token: ML-DSA-65, 4628 B
GET /jwks.json: AKP, no private fields
GET /protected with valid token: 200, verified
Independent verification with fetched JWKS: PASS
Tampered, missing and cross-site tokens: 401
Unknown route: 404
```

## node tokens/rs256-vs-mldsa.mjs 

```text
RS256: verified via public JWK (RSA); signature 256 B; token 548 B
  Token alone <= 4096 B: true; cookie string 596 B fits 4096 B: true
  Tampered signature and expired token rejected: PASS
ML-DSA-65: verified via public JWK (AKP); signature 3309 B; token 4628 B
  Token alone <= 4096 B: false; cookie string 4676 B fits 4096 B: false
  Tampered signature and expired token rejected: PASS
Cookie accounting differs by browser. ML-DSA-65 exceeds 4096 B even before cookie metadata.
Use an opaque session ID in browser cookies; budget Authorization headers through every proxy.

Exit 0; expected 0: PASS
```

## node tokens/encrypt-rsa-oaep-vs-mlkem.mjs 

```text
RSA-OAEP-256: plaintext 26 B; RSA ciphertext 256 B; decrypted matches: PASS
  Direct RSA-2048 OAEP SHA-256 can encrypt at most 190 B. This is not a JWE.
ML-KEM-768: encapsulation 1088 B; shared secret 32 B
  HKDF-SHA384 salt 32 B; AES-256-GCM nonce 12 B; tag 16 B; ciphertext 26 B
  Transmitted binary fields 1174 B (excludes framing and public key); decrypted matches: PASS; tampered tag rejected: PASS
Teaching example only: not HPKE, not JWE, and no sender authentication.
JOSE encrypted-token migration uses HPKE drafts. Do not invent a production JWE algorithm name.

Exit 0; expected 0: PASS
```

## node tokens/passwords.mjs 

```text
scrypt: N=32768, r=8, p=1; salt 16 B; hash 32 B
Correct password accepted: PASS; wrong password rejected: PASS
Store salt, hash, algorithm and cost parameters. Tune costs on your deployment hardware.
Shor targets RSA and elliptic curves, not password hashing or AES. Weak passwords remain weak.
Grover offers a theoretical quadratic search speedup, not a practical password-hash bypass.
AES-256 and SHA-384 are useful symmetric/hash choices; SHA-384 is not a password KDF.

Exit 0; expected 0: PASS
```

## TLS 1.2 rejection on 8443

```text
PASS: ERR_SSL_TLSV1_ALERT_PROTOCOL_VERSION
```

## TLS 1.2 rejection on 9443

```text
PASS: ERR_SSL_TLSV1_ALERT_PROTOCOL_VERSION
```

## Cleanup and result

```text
Both server processes stopped.
Unexpected failures: 0
The legacy forced-PQ handshake failure is an expected PASS.
Docker/nginx: UNTESTED, Docker unavailable. Public sites and browser UI: not part of this automated run.
```
