import { TOKENS } from "../tokens.js";

export function requireAuth(req, res, next) {
  const header = req.get("Authorization") || "";
  // TODO: remove bare-token support once old clients send "Bearer <token>"
  const token = header.startsWith("Bearer ") ? header.slice(7) : header;
  const user = token && TOKENS[token];
  if (!user) return res.status(401).json({ error: "unauthorized" });
  req.user = user;
  next();
}

export function requireRole(role) {
  return (req, res, next) => {
    if (req.user?.role !== role) return res.status(403).json({ error: "forbidden" });
    next();
  };
}
