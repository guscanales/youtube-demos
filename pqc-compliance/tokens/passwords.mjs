import { scrypt as scryptCallback, randomBytes, timingSafeEqual } from 'node:crypto';
import { promisify } from 'node:util';
import assert from 'node:assert/strict';
const scrypt = promisify(scryptCallback);
const params = { N: 32768, r: 8, p: 1, maxmem: 64 * 1024 * 1024 };
const salt = randomBytes(16);
const password = 'demo-only: a long randomly generated passphrase';
const storedHash = await scrypt(password, salt, 32, params);
async function matches(candidate) {
  return timingSafeEqual(storedHash, await scrypt(candidate, salt, 32, params));
}
assert.equal(await matches(password), true);
assert.equal(await matches('wrong password'), false);
console.log(`scrypt: N=${params.N}, r=${params.r}, p=${params.p}; salt ${salt.length} B; hash ${storedHash.length} B`);
console.log('Correct password accepted: PASS; wrong password rejected: PASS');
console.log('Store salt, hash, algorithm and cost parameters. Tune costs on your deployment hardware.');
console.log('Shor targets RSA and elliptic curves, not password hashing or AES. Weak passwords remain weak.');
console.log('Grover offers a theoretical quadratic search speedup, not a practical password-hash bypass.');
console.log('AES-256 and SHA-384 are useful symmetric/hash choices; SHA-384 is not a password KDF.');
