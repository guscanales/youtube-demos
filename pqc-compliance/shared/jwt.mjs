import { generateKeyPairSync, createPublicKey, sign, verify } from 'node:crypto';

const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');
const issuer = 'pqc-demo';
const audience = 'pqc-demo-api';

export function createSigner(alg) {
  if (!['RS256', 'ML-DSA-65'].includes(alg)) throw new Error('Unsupported algorithm');
  const { publicKey, privateKey } = alg === 'RS256'
    ? generateKeyPairSync('rsa', { modulusLength: 2048 })
    : generateKeyPairSync('ml-dsa-65');
  // Node exports RFC 9964 AKP JWKs natively, including alg and raw pub.
  const jwk = { ...publicKey.export({ format: 'jwk' }), alg, kid: `${alg}-demo`, use: 'sig' };
  // Verify through the exported public JWK, so /jwks.json is exercised too.
  const verificationKey = createPublicKey({ key: jwk, format: 'jwk' });
  const digest = alg === 'RS256' ? 'sha256' : null; // pure ML-DSA, not HashML-DSA
  return {
    alg, jwk,
    issue(claims = {}) {
      const now = Math.floor(Date.now() / 1000);
      const input = `${encode({ alg, typ: 'JWT', kid: jwk.kid })}.${encode({
        sub: 'user-123', role: 'viewer', iss: issuer, aud: audience,
        iat: now, exp: now + 900, ...claims,
      })}`;
      return `${input}.${sign(digest, Buffer.from(input), privateKey).toString('base64url')}`;
    },
    verify(token) {
      if (typeof token !== 'string' || token.length > 16000) throw new Error('Invalid token');
      const parts = token.split('.');
      if (parts.length !== 3 || parts.some(p => !/^[A-Za-z0-9_-]+$/.test(p))) throw new Error('Invalid compact JWT');
      const [h, p, s] = parts;
      const header = JSON.parse(Buffer.from(h, 'base64url'));
      if (header.alg !== alg || header.kid !== jwk.kid || header.typ !== 'JWT' || header.crit || header.b64 !== undefined) {
        throw new Error('Unexpected JWT header');
      }
      if (!verify(digest, Buffer.from(`${h}.${p}`), verificationKey, Buffer.from(s, 'base64url'))) {
        throw new Error('Invalid signature');
      }
      const payload = JSON.parse(Buffer.from(p, 'base64url'));
      const now = Math.floor(Date.now() / 1000);
      if (payload.iss !== issuer || payload.aud !== audience ||
          !Number.isFinite(payload.exp) || payload.exp <= now ||
          !Number.isFinite(payload.iat) || payload.iat > now ||
          typeof payload.sub !== 'string') throw new Error('Invalid claims');
      return payload;
    },
  };
}
