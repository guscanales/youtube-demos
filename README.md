# Tech With Gus

Self-contained demos from the Tech With Gus YouTube channel.

| Folder | Episode | Description |
| --- | --- | --- |
| [ai-os](ai-os/) | 03 | A demo Obsidian vault for running your life with AI: one memory, many models, skills and scheduled loops. Fictional data. |
| [rag-vs-long-context](rag-vs-long-context/) | 05 | RAG vs long context vs fine-tuning on the same docs: a 50-line RAG, 15 test questions, and every run. |
| [local-vs-paid-coding-ai](local-vs-paid-coding-ai/) | 06 | Free local model vs paid Claude, same tool: 7 coding tasks with hidden checks and a 421K-token long-context test. |
| [pqc-compliance](pqc-compliance/) | 13 | Compare classical and post-quantum TLS key exchange and token signatures. |
| [trust-your-code](trust-your-code/) | 14 | Test a security pipeline against seven deliberately planted defects. |
| [short-claude-md](short-claude-md/) | Tip | A bloated 250-line CLAUDE.md vs a 12-line one, plus a path-scoped rule and a Stop hook. /context all: 3.6k → 165 tokens. |

## How this repo works

One folder per video, each self-contained with its own README and local commands.
Shared GitHub Actions live in the root `.github/workflows/` with demo path filters.

Ep 03, 05 and 06 started as separate repositories. They moved here with their git
history, and the old repositories are archived with a pointer to their folder.
