#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Serve Python 3.11 o superiore: https://www.python.org/downloads/macos/"
  exit 1
fi
PYTHON=""
for candidate in python3 python3.13 python3.12 python3.11; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    PYTHON="$candidate"
    break
  fi
done
if [ -z "$PYTHON" ]; then
  echo "Serve Python 3.11 o superiore: https://www.python.org/downloads/macos/"
  exit 1
fi
if [ ! -x .venv/bin/python ]; then
  "$PYTHON" -m venv .venv
fi
if [ ! -f .venv/.turbo_requirements ] || ! cmp -s requirements-local.txt .venv/.turbo_requirements; then
  echo "Installazione iniziale delle dipendenze gratuite..."
  .venv/bin/python -m pip install -r requirements-local.txt
  cp requirements-local.txt .venv/.turbo_requirements
fi
if command -v caffeinate >/dev/null 2>&1; then
  exec caffeinate -i .venv/bin/python turbo_locale.py "$@"
fi
exec .venv/bin/python turbo_locale.py "$@"
