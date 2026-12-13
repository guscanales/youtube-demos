import { Router } from "express";
import { TOKENS } from "../tokens.js";

const router = Router();

router.get("/stats", (req, res) => {
  res.json({ users: Object.keys(TOKENS).length, uptime: process.uptime() });
});

export default router;
