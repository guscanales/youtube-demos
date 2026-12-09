#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "$(git symbolic-ref --short HEAD)" != main ]]; then
  echo 'Start on main with the clean fixture.' >&2; exit 1
fi
# Refuse to overwrite any edits to the patch targets.
git -C .. apply --check --directory=trust-your-code trust-your-code/pr/planted-bugs.patch
if git rev-parse --verify HEAD >/dev/null 2>&1; then
  if [[ -n "$(git status --porcelain)" ]]; then
    echo 'Commit or stash your own work before applying the demo patch.' >&2; exit 1
  fi
  git switch -c feature/bad-pr
else
  # An unborn repository has no branch object until YOU make its first commit.
  # Keep the staged clean baseline; change only symbolic HEAD and working files.
  git symbolic-ref HEAD refs/heads/feature/bad-pr
fi
git -C .. apply --directory=trust-your-code trust-your-code/pr/planted-bugs.patch
echo 'Applied seven defects on feature/bad-pr. The preview job is disabled.'
echo 'Restore from repo root: git apply -R --directory=trust-your-code trust-your-code/pr/planted-bugs.patch; git symbolic-ref HEAD refs/heads/main'
