#!/usr/bin/env bash
# The project gate. Runs in the pre-commit hook and by hand.
# Order: lint, format (check mode), types, size cap, tests.
set -euo pipefail
cd "$(dirname "$0")/.."

PY=python3
RUFF=ruff
MYPY=mypy
if [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
  [ -x .venv/bin/ruff ] && RUFF=.venv/bin/ruff
  [ -x .venv/bin/mypy ] && MYPY=.venv/bin/mypy
fi

echo "== ruff check =="
"$RUFF" check .

echo "== ruff format --check =="
"$RUFF" format --check .

echo "== mypy =="
"$MYPY"

echo "== size cap (1000 lines) =="
"$PY" tools/check_lines.py

echo "== pytest =="
if ! "$PY" -m pytest --version >/dev/null 2>&1; then
  echo "pytest is missing for $PY. Install the gate tooling:" >&2
  echo "  uv pip install -r requirements-dev.txt" >&2
  exit 1
fi
"$PY" -m pytest -q tests

echo "== all gates passed =="
