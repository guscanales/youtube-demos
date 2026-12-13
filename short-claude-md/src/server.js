import express from "express";
import { requireAuth, requireRole } from "./middleware/auth.js";
import users from "./routes/users.js";
import orders from "./routes/orders.js";
import invoices from "./routes/invoices.js";
import admin from "./routes/admin.js";

const app = express();
app.use(express.json());
app.use("/users", requireAuth, users);
app.use("/orders", requireAuth, orders);
app.use("/invoices", requireAuth, invoices);
app.use("/admin", requireAuth, requireRole("admin"), admin);
app.listen(3000, () => console.log("orders-api on :3000"));
