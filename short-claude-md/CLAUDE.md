# orders-api

## Commands
- Run all tests: npm test
- Run one test file: node --test test/auth.test.js
- Start the API: npm start (port 3000)

## Gotchas
- src/middleware/auth.js still accepts a bare token without "Bearer ". Old clients need it: don't remove it, and don't copy that pattern into new code.

## Decisions
- Errors are JSON shaped { "error": "message" }. There's no helper, just keep the shape.
