# Exact application changes

Both entry points call the same shared/app.mjs and shared/jwt.mjs. The complete entry-point diff is:

```diff
--- site-legacy/server.mjs	2026-12-08 23:34:20
+++ site-pq/server.mjs	2026-12-08 23:34:20
@@ -1,8 +1,8 @@
 import { startApp } from '../shared/app.mjs';
 
 startApp({
-  name: 'Classical',
-  port: 8443,
-  ecdhCurve: 'X25519:P-256',
-  alg: 'RS256',
+  name: 'Post-quantum',
+  port: 9443,
+  ecdhCurve: 'X25519MLKEM768:X25519:P-256',
+  alg: 'ML-DSA-65',
 });
```

The name and port keep the demos distinguishable. The cryptographic changes are the group list and algorithm. The shared signer generates RSA-2048 for RS256 or ML-DSA-65, and Node exports the matching RSA or AKP public JWK. Both apps still use the same classical RSA development certificate.

The nginx reference changes the group list from `X25519:prime256v1` to `X25519MLKEM768:X25519:prime256v1` and adds `large_client_header_buffers 4 16k`. Its upstream also points to the corresponding app; the PQ upstream explicitly offers the hybrid group.
