#!/bin/sh
# Clones the exact commits the tests use and builds one venv per checkout. Needs git and Python 3.11+.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}

[ -d humanize ] || git clone -q https://github.com/python-humanize/humanize.git humanize
git -C humanize checkout -q d16e635            # the day before the real fix (PR #479)
[ -d humanize/.venv ] || "$PY" -m venv humanize/.venv
humanize/.venv/bin/pip install -q pytest freezegun   # tests import from src/ via PYTHONPATH

[ -d rich-full ] || git clone -q https://github.com/Textualize/rich.git rich-full
for t in "h1 05ff9709" "h2 fc41075a"; do      # the commit before each real fix (PR #3938, PR #4070)
  set -- $t
  [ -d rich-$1 ] || git -C rich-full worktree add -q --detach ../rich-$1 $2
  [ -d rich-$1/.venv ] || "$PY" -m venv rich-$1/.venv
  rich-$1/.venv/bin/pip install -q -e rich-$1 pytest attrs
done

mkdir -p longctx
[ -d longctx/rich ] || git clone -q https://github.com/Textualize/rich.git longctx/rich
git -C longctx/rich checkout -q 3a109cc       # the version the long-context test pastes in
echo "ready. Check the hidden tests with: python3 run.py validate"
