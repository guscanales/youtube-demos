---
paths:
  - "src/routes/admin.js"
---
Admin routes are already behind requireRole("admin") in src/server.js. Don't add role checks inside this router.
