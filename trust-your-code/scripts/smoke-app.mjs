import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const token = randomBytes(24).toString('hex');
const port = 18080;
const child = spawn(process.execPath, ['app/server.js'], {
  env: { ...process.env, DEMO_TOKEN: token, PORT: String(port) }, stdio: 'pipe'
});
let log = '';
child.stderr.on('data', data => { log += data; });
const origin = `http://127.0.0.1:${port}`;
try {
  let ready = false;
  for (let i = 0; i < 50; i++) {
    try { ready = (await fetch(`${origin}/health`)).ok; } catch {}
    if (ready) break;
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  assert.ok(ready, `App did not start: ${log}`);
  assert.equal((await fetch(`${origin}/notes`)).status, 401);
  const headers = { authorization: `Bearer ${token}` };
  const found = await (await fetch(`${origin}/notes?q=Record`, { headers })).json();
  assert.equal(found.length, 1);
  const injected = await (await fetch(`${origin}/notes?q=${encodeURIComponent("' OR 1=1 --")}`, { headers })).json();
  if (process.argv.includes('--expect-bad')) assert.equal(injected.length, 2);
  else assert.deepEqual(injected, []);
  assert.equal((await fetch(`${origin}/notes?q=${'x'.repeat(101)}`, { headers })).status, 400);
  console.log('PASS: health, auth, search, query bound, SQL injection behavior');
} finally {
  child.kill('SIGTERM');
}
