import https from 'node:https';
import { readFileSync } from 'node:fs';
import { createSigner } from './jwt.mjs';

export function startApp(config) {
  const signer = createSigner(config.alg); // Ephemeral demo keys rotate on restart.
  const server = https.createServer({
    key: readFileSync(new URL('../certs/key.pem', import.meta.url)),
    cert: readFileSync(new URL('../certs/cert.pem', import.meta.url)),
    minVersion: 'TLSv1.3', maxVersion: 'TLSv1.3',
    ecdhCurve: config.ecdhCurve,
    maxHeaderSize: 16384,
  }, (req, res) => {
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    const json = (status, data) => {
      res.writeHead(status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(data, null, 2));
    };
    if (req.method !== 'GET') return json(405, { error: 'Use GET' });
    const path = new URL(req.url, 'https://localhost').pathname;
    if (path === '/jwks.json') return json(200, { keys: [signer.jwk] });
    if (path === '/token') return json(200, { token: signer.issue(), alg: config.alg });
    if (path === '/protected') {
      try {
        const match = /^Bearer ([^\s]+)$/i.exec(req.headers.authorization ?? '');
        if (!match) throw new Error('Missing Bearer token');
        return json(200, { verified: true, alg: config.alg, payload: signer.verify(match[1]) });
      } catch {
        res.setHeader('WWW-Authenticate', 'Bearer');
        return json(401, { error: 'Missing, expired or invalid Bearer token' });
      }
    }
    if (path !== '/') return json(404, { error: 'Not found' });
    const info = req.socket.getEphemeralKeyInfo?.();
    const group = info?.name ?? 'Unavailable on this server socket. Run the TLS client check or inspect Chrome DevTools Security.';
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${config.name} | PQC demo</title><meta name="description" content="Compare TLS key exchange and JWT signing in a local PQC demo.">
<style>
:root { color-scheme: light; --paper: #faf9f6; --ink: #202522; --link: #185b44; --line: #b4bbb4; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 18px/1.6 system-ui,sans-serif; }
main { max-width: 68ch; padding: 40px 24px; margin: auto; }
h1 { font-size: clamp(1.8rem,5vw,2.8rem); line-height: 1.15; margin: 0 0 32px; }
dl { border-block: 1px solid var(--line); padding-block: 20px; }
dt { font-weight: 700; } dd { margin: 0 0 18px; overflow-wrap: anywhere; }
a { color: var(--link); text-underline-offset: .2em; } a:hover { text-decoration-thickness: 3px; }
a:focus-visible { outline: 3px solid var(--link); outline-offset: 4px; }
nav { display: flex; flex-wrap: wrap; gap: 12px 28px; } nav a { padding-block: 10px; }
code { overflow-wrap: anywhere; } ::selection { background: var(--link); color: var(--paper); }
</style></head><body><main id="main">
<h1>${config.name} cryptography</h1>
<dl><dt>TLS protocol</dt><dd>${req.socket.getProtocol()}</dd>
<dt>Negotiated group</dt><dd>${group}</dd>
<dt>Configured group list</dt><dd><code>${config.ecdhCurve}</code></dd>
<dt>JWT signature</dt><dd><code>${config.alg}</code></dd></dl>
<p>The configured list describes what this server accepts. The negotiated group describes one connection.</p>
<nav aria-label="Demo endpoints"><a href="/token">Issue a demo token</a><a href="/jwks.json">Read public keys</a></nav>
<p>Send the token to <code>GET /protected</code> as <code>Authorization: Bearer &lt;token&gt;</code>.</p>
<p>This local example uses a self-signed RSA certificate. Hybrid key exchange and token signatures are separate changes. This is a migration demo, not a compliance certification.</p>
</main></body></html>`);
  });
  server.on('tlsClientError', err => console.error(`TLS client rejected: ${err.code}`));
  server.listen(config.port, process.env.DEMO_BIND_HOST || '127.0.0.1', () => console.log(`${config.name}: https://localhost:${config.port} | ${config.ecdhCurve} | ${config.alg}`));
  return server;
}
