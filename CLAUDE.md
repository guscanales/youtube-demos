# YouTube demos

Every new Tech With Gus video demo goes in a new folder here. Never create a new
GitHub repository for a demo. Each folder has its own README and local instructions.

GitHub Actions only run from the root `.github/workflows/`. Any demo workflow must
live there, filter events to its demo folder with `paths`, and prefix its name with
the demo identifier. Repository posture workflows may scan the whole repository.

Never include secrets, private infrastructure hostnames or private IP addresses.
Keep generated credentials, certificates, scanner tools and raw results ignored.
Read each demo's CLAUDE.md before editing it. Do not enable planted unsafe workflows.
