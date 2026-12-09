import assert from 'node:assert/strict';
import {
  generateKeyPairSync, publicEncrypt, privateDecrypt, encapsulate, decapsulate,
  hkdfSync, randomBytes, createCipheriv, createDecipheriv, constants,
} from 'node:crypto';

const secret = Buffer.from('secret-demo-token:user-123');
const rsa = generateKeyPairSync('rsa', { modulusLength: 2048 });
const encrypted = publicEncrypt({ key: rsa.publicKey, oaepHash: 'sha256', padding: constants.RSA_PKCS1_OAEP_PADDING }, secret);
const decrypted = privateDecrypt({ key: rsa.privateKey, oaepHash: 'sha256', padding: constants.RSA_PKCS1_OAEP_PADDING }, encrypted);
assert.deepEqual(decrypted, secret);
console.log(`RSA-OAEP-256: plaintext ${secret.length} B; RSA ciphertext ${encrypted.length} B; decrypted matches: PASS`);
console.log('  Direct RSA-2048 OAEP SHA-256 can encrypt at most 190 B. This is not a JWE.');
const kem = generateKeyPairSync('ml-kem-768');
const { sharedKey, ciphertext: encapsulation } = encapsulate(kem.publicKey);
const recoveredKey = decapsulate(kem.privateKey, encapsulation);
assert.deepEqual(sharedKey, recoveredKey);
const salt = randomBytes(32);
const context = Buffer.from('pqc-teaching-example:v1:ML-KEM-768+HKDF-SHA384+AES-256-GCM');
const derive = key => Buffer.from(hkdfSync('sha384', key, salt, context, 32));
const iv = randomBytes(12);
const cipher = createCipheriv('aes-256-gcm', derive(sharedKey), iv);
cipher.setAAD(context);
const ciphertext = Buffer.concat([cipher.update(secret), cipher.final()]);
const tag = cipher.getAuthTag();
function decrypt(authTag) {
  const decipher = createDecipheriv('aes-256-gcm', derive(recoveredKey), iv);
  decipher.setAAD(context);
  decipher.setAuthTag(authTag);
  return Buffer.concat([decipher.update(ciphertext), decipher.final()]);
}
assert.deepEqual(decrypt(tag), secret);
const badTag = Buffer.from(tag); badTag[0] ^= 1;
assert.throws(() => decrypt(badTag));
const total = encapsulation.length + salt.length + iv.length + tag.length + ciphertext.length;
console.log(`ML-KEM-768: encapsulation ${encapsulation.length} B; shared secret ${sharedKey.length} B`);
console.log(`  HKDF-SHA384 salt ${salt.length} B; AES-256-GCM nonce ${iv.length} B; tag ${tag.length} B; ciphertext ${ciphertext.length} B`);
console.log(`  Transmitted binary fields ${total} B (excludes framing and public key); decrypted matches: PASS; tampered tag rejected: PASS`);
console.log('Teaching example only: not HPKE, not JWE, and no sender authentication.');
console.log('JOSE encrypted-token migration uses HPKE drafts. Do not invent a production JWE algorithm name.');
