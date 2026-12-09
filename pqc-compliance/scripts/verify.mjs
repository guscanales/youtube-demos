import { spawn } from 'node:child_process';
import { once } from 'node:events';
import https from 'node:https';
import tls from 'node:tls';
import { readFileSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const report = [`# Local verification\n\nRun: ${new Date().toISOString()}\n\nNode ${process.version}; OpenSSL ${process.versions.openssl}; ${process.platform} ${process.arch}.\n\nThese are actual captured results. No Docker or global tools were installed.\n`];
const servers = [];
let failures = 0;
function record(label, output) {
  console.log(`${label}\n${output}`);
  report.push(`## ${label}\n\n\`\`\`text\n${output.trim()}\n\`\`\`\n`);
}
async function run(file, args = [], expected = 0) {
  const child = spawn(process.execPath, [file, ...args]);
  let output = '';
  child.stdout.on('data', chunk => output += chunk);
  child.stderr.on('data', chunk => output += chunk);
  const [code] = await once(child, 'close');
  const pass = code === expected;
  if (!pass) failures++;
  record(`node ${file} ${args.join(' ')}`, `${output}\nExit ${code}; expected ${expected}: ${pass ? 'PASS' : 'FAIL'}`);
}
async function start(file) {
  const child = spawn(process.execPath, [file], { stdio: ['ignore', 'pipe', 'pipe'] });
  servers.push(child);
  const ready = new Promise((resolve, reject) => {
    child.stdout.on('data', data => { if (data.toString().includes('https://localhost:')) resolve(data.toString().trim()); });
    child.once('exit', code => reject(new Error(`${file} exited before ready (${code})`)));
    child.once('error', reject);
  });
  record(file, await Promise.race([ready, new Promise((_, reject) => {
    const timer = setTimeout(() => reject(new Error('Startup timeout')), 10000); timer.unref();
  })]));
}
const ca = readFileSync('certs/cert.pem');
function get(port, path, token) {
  return new Promise((resolve, reject) => {
    const req = https.get({ hostname: 'localhost', port, path, ca, agent: false,
      headers: token ? { Authorization: `Bearer ${token}` } : {} }, res => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => resolve({ status: res.statusCode, body }));
    });
    req.on('error', reject);
  });
}
try {
  await start('site-legacy/server.mjs');
  await start('site-pq/server.mjs');
  for (const port of [8443, 9443]) {
    await run('scripts/check-tls.mjs', [`localhost:${port}`]);
    await run('scripts/check-tls.mjs', [`localhost:${port}`, '--pq-only'], port === 8443 ? 1 : 0);
    const page = await get(port, '/');
    assert.equal(page.status, 200);
    const issued = await get(port, '/token');
    assert.equal(issued.status, 200);
    const { token, alg } = JSON.parse(issued.body);
    const jwks = JSON.parse((await get(port, '/jwks.json')).body);
    assert.equal(jwks.keys[0].kty, port === 8443 ? 'RSA' : 'AKP');
    assert.equal(jwks.keys[0].d, undefined);
    assert.equal(jwks.keys[0].priv, undefined);
    const valid = await get(port, '/protected', token);
    assert.equal(valid.status, 200);
    assert.equal(JSON.parse(valid.body).verified, true);
    const parts = token.split('.');
    const sig = Buffer.from(parts[2], 'base64url'); sig[0] ^= 1;
    assert.equal((await get(port, '/protected', `${parts[0]}.${parts[1]}.${sig.toString('base64url')}`)).status, 401);
    assert.equal((await get(port, '/protected')).status, 401);
    assert.equal((await get(port, '/missing')).status, 404);
    const otherPort = port === 8443 ? 9443 : 8443;
    assert.equal((await get(otherPort, '/protected', token)).status, 401);
    // Use the full key returned by /jwks.json to verify outside the app.
    const { createPublicKey, verify } = await import('node:crypto');
    assert(verify(alg === 'RS256' ? 'sha256' : null, Buffer.from(parts.slice(0, 2).join('.')),
      createPublicKey({ key: jwks.keys[0], format: 'jwk' }), Buffer.from(parts[2], 'base64url')));
    record(`HTTPS endpoints on ${port}`, `GET /: 200\n${/Negotiated group<\/dt><dd>(.*?)<\/dd>/.exec(page.body)?.[1]}\nGET /token: ${alg}, ${Buffer.byteLength(token)} B\nGET /jwks.json: ${jwks.keys[0].kty}, no private fields\nGET /protected with valid token: 200, verified\nIndependent verification with fetched JWKS: PASS\nTampered, missing and cross-site tokens: 401\nUnknown route: 404`);
  }
  for (const file of ['tokens/rs256-vs-mldsa.mjs', 'tokens/encrypt-rsa-oaep-vs-mlkem.mjs', 'tokens/passwords.mjs']) await run(file);
  // A TLS 1.2 client must fail against both TLS 1.3-only sites.
  for (const port of [8443, 9443]) {
    const error = await new Promise((resolve, reject) => {
      const socket = tls.connect({ host: 'localhost', port, ca, maxVersion: 'TLSv1.2' });
      socket.once('secureConnect', () => { socket.destroy(); reject(new Error('TLS 1.2 unexpectedly accepted')); });
      socket.once('error', resolve);
    });
    record(`TLS 1.2 rejection on ${port}`, `PASS: ${error.code}`);
  }
} catch (error) {
  failures++;
  record('Unexpected failure', error.stack);
} finally {
  await Promise.all(servers.map(async server => {
    if (server.exitCode !== null) return;
    const closed = once(server, 'close');
    server.kill('SIGTERM');
    await closed;
  }));
  record('Cleanup and result', `Both server processes stopped.\nUnexpected failures: ${failures}\nThe legacy forced-PQ handshake failure is an expected PASS.\nDocker/nginx: UNTESTED, Docker unavailable. Public sites and browser UI: not part of this automated run.`);
  writeFileSync('VERIFY.md', report.join('\n'));
  process.exitCode = failures ? 1 : 0;
}
