import { Router } from "express";

const router = Router();
const items = [];

router.get("/", (req, res) => {
  res.json(items.filter((x) => x.owner === req.user.id));
});

router.post("/", (req, res) => {
  const item = { ...req.body, id: items.length + 1, owner: req.user.id };
  items.push(item);
  res.status(201).json(item);
});

export default router;
