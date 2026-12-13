# short-claude-md

Tip reel: "Claude ignores your CLAUDE.md? Make it shorter."

A tiny Express API (orders-api) with two versions of its project instructions:

- `CLAUDE.long.md`: the bloated version, 250 lines: IMPORTANT in caps, a folder tour, an architecture essay, an Express primer, style rules a linter should own.
- `CLAUDE.md`: the short version, 12 lines. Only what Claude can't work out from the code: the test commands, one trap, one team decision.

What moved out of the file:

- `.claude/rules/admin.md`: a rule for one file, loaded only when Claude works on `src/routes/admin.js` (path-scoped rule).
- `.claude/settings.json`: "always run the tests" became a Stop hook. Claude can't finish while `npm test` fails.

Measure it yourself: run `/context all` in a new Claude Code session here and look at **Memory files**. To compare, swap `CLAUDE.long.md` in as `CLAUDE.md`.

Guidance: https://code.claude.com/docs/en/best-practices and https://code.claude.com/docs/en/memory (target under 200 lines; adding IMPORTANT probably won't fix an ignored line).

```bash
npm install
npm test
```
