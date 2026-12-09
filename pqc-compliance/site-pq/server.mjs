import { startApp } from '../shared/app.mjs';

startApp({
  name: 'Post-quantum',
  port: 9443,
  ecdhCurve: 'X25519MLKEM768:X25519:P-256',
  alg: 'ML-DSA-65',
});
