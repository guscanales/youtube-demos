import assert from 'node:assert/strict';
import { createSigner } from '../shared/jwt.mjs';

for (const alg of ['RS256', 'ML-DSA-65']) {
  const signer = createSigner(alg);
  const token = signer.issue();
  assert.equal(signer.verify(token).sub, 'user-123');
  const parts = token.split('.');
  const signature = Buffer.from(parts[2], 'base64url');
  signature[0] ^= 1;
  assert.throws(() => signer.verify(`${parts[0]}.${parts[1]}.${signature.toString('base64url')}`));
  assert.throws(() => signer.verify(signer.issue({ exp: 1 })));
  const bytes = Buffer.byteLength(token);
  const cookieBytes = Buffer.byteLength(`session=${token}; Path=/; Secure; HttpOnly; SameSite=Lax`);
  console.log(`${alg}: verified via public JWK (${signer.jwk.kty}); signature ${signature.length} B; token ${bytes} B`);
  console.log(`  Token alone <= 4096 B: ${bytes <= 4096}; cookie string ${cookieBytes} B fits 4096 B: ${cookieBytes <= 4096}`);
  console.log('  Tampered signature and expired token rejected: PASS');
}
console.log('Cookie accounting differs by browser. ML-DSA-65 exceeds 4096 B even before cookie metadata.');
console.log('Use an opaque session ID in browser cookies; budget Authorization headers through every proxy.');
