import tls from 'node:tls';
import { readFileSync } from 'node:fs';
import { isIP } from 'node:net';

const args = process.argv.slice(2);
const target = args.find(arg => !arg.startsWith('--'));
if (!target) {
  console.error('Usage: node scripts/check-tls.mjs <host:port> [--pq-only] [--insecure]');
  process.exit(2);
}
const url = new URL(`https://${target}`);
const host = url.hostname.replace(/^\[|\]$/g, '');
const port = Number(url.port || 443);
const local = ['localhost', '127.0.0.1', '::1'].includes(host);
const groups = args.includes('--pq-only') ? 'X25519MLKEM768' : 'X25519MLKEM768:X25519:P-256';
console.log(`Target: ${target}; offered groups: ${groups}`);
console.log(`OpenSSL 3.5+: openssl s_client -connect ${target} ${isIP(host) ? '' : `-servername ${host} `}-tls1_3 -groups ${groups} -brief </dev/null`);
console.log(local ? 'Trust: local demo certs/cert.pem' : `Trust: ${args.includes('--insecure') ? 'DISABLED explicitly' : 'system CAs'}`);
const socket = tls.connect({
  host, port, servername: isIP(host) ? undefined : host,
  minVersion: 'TLSv1.3', maxVersion: 'TLSv1.3', ecdhCurve: groups,
  ca: local ? readFileSync(new URL('../certs/cert.pem', import.meta.url)) : undefined,
  rejectUnauthorized: !args.includes('--insecure'),
}, () => {
  const info = socket.getEphemeralKeyInfo();
  console.log(`PASS: ${socket.getProtocol()}; negotiated group: ${info?.name ?? JSON.stringify(info)}`);
  socket.end();
});
socket.setTimeout(10000, () => socket.destroy(new Error('TLS timeout')));
socket.on('error', err => {
  console.error(`FAIL: ${err.code ?? ''} ${err.message}`);
  process.exitCode = 1;
});
