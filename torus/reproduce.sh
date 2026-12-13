#!/bin/sh
# One-command reproduction of the TORUS manuscript figures from this package.
# Creates venv/ with the pinned packages on first use, then runs tests/reproduce.py.
# usage: ./reproduce.sh [--full] [--jobs N]
set -e
cd "$(dirname "$0")"
if [ ! -x venv/bin/python ]; then
  python3 -m venv venv
  venv/bin/pip install -q -r requirements.txt
fi
exec venv/bin/python tests/reproduce.py "$@"
