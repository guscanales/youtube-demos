import test from "node:test";
import assert from "node:assert/strict";
import { requireAuth } from "../src/middleware/auth.js";

const run = (auth) => {
  const req = { get: () => auth }; let status = 200, user;
  const res = { status(s) { status = s; return this; }, json() { return this; } };
  requireAuth(req, res, () => { user = req.user; });
  return { status, user };
};

test("Bearer token is accepted", () => assert.equal(run("Bearer tok-alice").user.name, "alice"));
test("bare token still works for old clients", () => assert.equal(run("tok-bob").user.name, "bob"));
test("unknown token gets 401", () => assert.equal(run("Bearer nope").status, 401));
