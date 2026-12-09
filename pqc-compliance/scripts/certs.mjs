import { mkdirSync, writeFileSync, chmodSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const dir = new URL('../certs/', import.meta.url);
mkdirSync(dir, { recursive: true, mode: 0o700 });
const config = new URL('openssl.cnf', dir);
writeFileSync(config, `[req]
distinguished_name = dn
x509_extensions = extensions
prompt = no
[dn]
CN = localhost
[extensions]
subjectAltName = DNS:localhost,IP:127.0.0.1,IP:::1
basicConstraints = critical,CA:FALSE
keyUsage = critical,digitalSignature,keyEncipherment
extendedKeyUsage = serverAuth
`);
execFileSync(process.env.OPENSSL_BIN || '/usr/bin/openssl', [
  'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-sha256', '-days', '7',
  '-keyout', new URL('key.pem', dir).pathname,
  '-out', new URL('cert.pem', dir).pathname,
  '-config', config.pathname,
], { stdio: ['ignore', 'ignore', 'pipe'] });
chmodSync(new URL('key.pem', dir), 0o600);
console.log('Created certs/cert.pem and certs/key.pem, valid for 7 days, localhost + loopback SANs.');
console.log('Self-signed development certificate. No system trust settings were changed.');
