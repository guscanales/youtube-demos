import { startApp } from '../shared/app.mjs';

startApp({
  name: 'Classical',
  port: 8443,
  ecdhCurve: 'X25519:P-256',
  alg: 'RS256',
});
