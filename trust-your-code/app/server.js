import http from 'node:http';
import { DatabaseSync } from 'node:sqlite';
import { timingSafeEqual } from 'node:crypto';

const db = new DatabaseSync(':memory:');
db.exec("CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT); INSERT INTO notes(title) VALUES ('Record the demo'), ('Review the PR');");
const demoToken = process.env.DEMO_TOKEN;
if (!demoToken || demoToken.length < 16) throw new Error('Set DEMO_TOKEN to at least 16 characters');
const server = http.createServer((req, res) => {
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'");
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('Cross-Origin-Resource-Policy', 'same-origin');
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/health') { res.end('{"ok":true}'); return; }
  const supplied = Buffer.from(req.headers.authorization || '');
  const expected = Buffer.from(`Bearer ${demoToken}`);
  if (supplied.length !== expected.length || !timingSafeEqual(supplied, expected)) {
    res.writeHead(401); res.end('{"error":"unauthorized"}'); return;
  }
  if (req.method !== 'GET' || url.pathname !== '/notes') {
    res.writeHead(404); res.end('{"error":"not found"}'); return;
  }
  const q = url.searchParams.get('q') || '';
  if (q.length > 100) { res.writeHead(400); res.end('{"error":"query too long"}'); return; }
  try {
    const notes = db.prepare('SELECT id, title FROM notes WHERE title LIKE ?').all('%' + q + '%');
    res.end(JSON.stringify(notes));
  } catch {
    res.writeHead(400); res.end('{"error":"invalid query"}');
  }
});
server.listen(Number(process.env.PORT || 8080), process.env.HOST || '127.0.0.1');
