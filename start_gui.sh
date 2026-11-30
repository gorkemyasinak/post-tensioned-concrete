#!/usr/bin/env bash
# ptconcrete - start the graphical user interface on macOS / Linux.
# First run: creates a private Python environment in .venv and installs ptconcrete.
set -e
cd "$(dirname "$0")"
PY=python3
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  echo "Python 3.11 or newer is required: https://www.python.org/downloads/"
  exit 1
fi
if [ ! -x .venv/bin/python ]; then
  echo "Creating the Python environment (first run only)..."
  "$PY" -m venv .venv
fi
if [ ! -f .venv/installed.flag ]; then
  echo "Installing ptconcrete and its dependencies (numpy, markdown)..."
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -e .
  touch .venv/installed.flag
fi
echo "Starting ptconcrete. Your browser will open; press Ctrl+C here to stop."
exec .venv/bin/python -m ptconcrete.cli gui
