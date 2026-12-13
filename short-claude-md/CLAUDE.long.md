# CLAUDE.md for orders-api

IMPORTANT!!! ALWAYS READ THIS WHOLE FILE BEFORE DOING ANYTHING.
IMPORTANT: NEVER EVER skip the tests. ALWAYS run them. THIS IS CRITICAL!!!
IMPORTANT: YOU MUST follow every rule below. NO EXCEPTIONS.
IMPORTANT!!! Do NOT break the API. EVER.

## Project overview
orders-api is a small Express service that manages users, orders, invoices and an admin area.
It was started in 2024 as an internal tool and grew over time.
It exposes a JSON REST API on port 3000.
Every route except health checks requires a bearer token.
Admin routes additionally require the admin role.
The service is written in modern JavaScript using ES modules.
We use Node's built-in test runner, no Jest or Mocha.
The codebase favors small files and clear names.
There is no database yet; data lives in memory for the demo.
Please keep the code simple and readable at all times.

## Folder tour
- `src/`: all application code lives here.
- `src/server.js`: creates the Express app, registers JSON parsing, mounts every router and starts listening on port 3000.
- `src/tokens.js`: decodes and checks bearer tokens.
- `src/middleware/`: shared Express middleware.
- `src/middleware/auth.js`: requireAuth and requireRole live here.
- `src/routes/`: one router per resource.
- `src/routes/users.js`: user endpoints.
- `src/routes/orders.js`: order endpoints.
- `src/routes/invoices.js`: invoice endpoints.
- `src/routes/admin.js`: admin-only endpoints.
- `package.json`: scripts and dependencies.
- `package-lock.json`: locked dependency versions, do not edit by hand.
- `.gitignore`: ignores node_modules.

## Architecture
The app follows a classic layered Express architecture.
Requests enter through server.js, where express.json() parses the body.
Each resource is mounted under its own path prefix.
Authentication happens in middleware before the router runs.
requireAuth reads the Authorization header and sets req.user.
requireRole checks req.user.role against the role you pass in.
Routers are thin and contain the request handling logic directly.
We deliberately avoided controllers, services and repositories layers.
This keeps the call stack shallow and easy to follow in a debugger.
If the project grows we may introduce a service layer later.
State is kept in plain JavaScript objects inside each router module.
Because state is in memory, restarting the server resets all data.
Error handling is done per route with try/catch blocks.
Unhandled errors fall through to Express's default error handler.
Logging is done with console.log for now.
We may add a structured logger like pino in the future.
Configuration comes from constants in the code, not environment variables.
The port is hard-coded to 3000 in server.js.
CORS is not enabled because the API is only called server to server.
Rate limiting is not implemented yet.

## How Express works (background)
Express is a minimal web framework for Node.js.
An app is created by calling express().
Middleware functions receive req, res and next.
Calling next() passes control to the next middleware.
Routers are mini-apps that group related routes.
app.use() mounts middleware or routers on a path.
req.params holds route parameters like :id.
req.query holds the parsed query string.
req.body holds the parsed JSON body when express.json() is used.
res.json() sends a JSON response.
res.status() sets the HTTP status code.
Errors passed to next(err) go to error-handling middleware.

## HTTP status codes we use
- 200: OK
- 201: Created
- 204: No Content
- 400: Bad Request
- 401: Unauthorized, missing or bad token
- 403: Forbidden, wrong role
- 404: Not Found
- 409: Conflict
- 422: Unprocessable Entity
- 500: Internal Server Error

## Endpoint reference
### GET /users
- Purpose: list users.
- Auth: bearer token required.
- Returns JSON.
### GET /users/:id
- Purpose: get one user.
- Auth: bearer token required.
- Returns JSON.
### POST /users
- Purpose: create a user.
- Auth: bearer token required.
- Returns JSON.
### PATCH /users/:id
- Purpose: update a user.
- Auth: bearer token required.
- Returns JSON.
### DELETE /users/:id
- Purpose: delete a user.
- Auth: bearer token required.
- Returns JSON.
### GET /orders
- Purpose: list orders for the current user.
- Auth: bearer token required.
- Returns JSON.
### GET /orders/:id
- Purpose: get one order.
- Auth: bearer token required.
- Returns JSON.
### POST /orders
- Purpose: create an order.
- Auth: bearer token required.
- Returns JSON.
### PATCH /orders/:id
- Purpose: update an order.
- Auth: bearer token required.
- Returns JSON.
### DELETE /orders/:id
- Purpose: cancel an order.
- Auth: bearer token required.
- Returns JSON.
### GET /invoices
- Purpose: list invoices.
- Auth: bearer token required.
- Returns JSON.
### GET /invoices/:id
- Purpose: get one invoice.
- Auth: bearer token required.
- Returns JSON.
### POST /invoices
- Purpose: generate an invoice from orders.
- Auth: bearer token required.
- Returns JSON.
### GET /admin/stats
- Purpose: admin dashboard numbers.
- Auth: bearer token required. Admin role required.
- Returns JSON.
### POST /admin/reset
- Purpose: reset in-memory data.
- Auth: bearer token required. Admin role required.
- Returns JSON.

## Dependencies
- express: the web framework. We use version 4.
- node:test: built into Node, used for tests.
- node:assert: built into Node, used in tests.
- We avoid adding dependencies unless really needed.
- Ask before adding any new package.
- Check the license of any new package.
- Prefer packages with active maintenance.
- Pin exact versions in package-lock.json.
- Run npm audit before adding packages.
- Remove packages that are no longer used.

## Code style
- Use 2 spaces for indentation.
- Use double quotes for strings.
- Always use semicolons.
- Use const by default and let only when reassigning.
- Never use var.
- Use arrow functions for callbacks.
- Use template literals instead of string concatenation.
- Keep lines under 100 characters.
- Use camelCase for variables and functions.
- Use PascalCase for classes.
- Use UPPER_SNAKE_CASE for constants.
- Name files in lowercase.
- Put imports at the top of the file.
- Group imports: node built-ins, packages, then local files.
- Use async/await instead of .then() chains.
- Always handle promise rejections.
- Prefer early returns over nested if statements.
- Do not leave commented-out code.
- Remove unused variables.
- Remove unused imports.
- Add a trailing newline at the end of every file.
- Use strict equality (===).
- Avoid magic numbers; name them.
- Keep functions short.
- One export per concept.
- Write JSDoc for exported functions.
- Do not use default exports for utilities.
- Use Object.freeze for constant objects.
- Avoid mutating function arguments.
- Prefer array methods (map, filter) over for loops.

## Testing
- We use the built-in node:test module.
- Test files end in .test.js.
- Run the whole suite with: npm test
- Write a test for every new route.
- Tests should be independent of each other.
- Do not rely on test order.
- Use descriptive test names.
- Prefer many small tests over one big test.
- Mock nothing unless you must.
- IMPORTANT: ALWAYS RUN THE TESTS BEFORE YOU SAY YOU ARE DONE!!!

## Git workflow
- Create a branch for every change.
- Branch names: feature/<thing> or fix/<thing>.
- Write commit messages in the imperative mood.
- Keep the subject line under 72 characters.
- Reference the ticket number when there is one.
- Rebase on main before opening a pull request.
- Squash fixup commits before merging.
- Never force push to main.
- Delete branches after merging.
- Tag releases with semantic versions.

## Pull request checklist
- [ ] Tests pass locally.
- [ ] New code has tests.
- [ ] No console.log left behind except in server.js.
- [ ] No secrets in the diff.
- [ ] README updated if behavior changed.
- [ ] Screenshots for any UI change (we have no UI yet).
- [ ] At least one reviewer approved.

## Things to know
- src/middleware/auth.js still accepts a bare token without the Bearer prefix. Old clients depend on it. Do not remove it and do not copy that pattern into new code.
- Errors are returned as { error: "message" } JSON. The team decided this in a meeting; there is no helper for it, just follow the shape.
- IMPORTANT: admin routes must always go through requireRole("admin").

## Glossary
- **Order**: a purchase made by a user.
- **Invoice**: a bill generated from one or more orders.
- **Admin**: a user with the admin role.
- **Token**: the bearer credential sent in the Authorization header.
- **Router**: an Express Router grouping routes for one resource.
- **Middleware**: a function that runs before route handlers.
- **Role**: a string on the user, like admin or member.

## History
- 2024-03: project created as a prototype.
- 2024-06: added invoices.
- 2024-09: added admin area.
- 2025-01: moved from CommonJS to ES modules.
- 2025-04: replaced Mocha with node:test.
- 2025-08: consolidated auth checks into middleware.
- 2026-02: started tracking work in this file.

## Final reminders
IMPORTANT!!! Re-read this file if you are unsure about anything.
IMPORTANT: ALWAYS keep the code clean.
IMPORTANT: NEVER skip tests. NEVER.
IMPORTANT: When in doubt, ask.
Thank you for following all of these rules!
