#!/bin/sh
# Record-level reconstruction checks of the TORUS package. No computation of the manuscript is re-executed.
# Creates venv/ with the pinned packages on first use, then runs tests/reconstruct_records.py.
# usage: ./reconstruct.sh [--only CHECK1,CHECK2] [--rev PATH_TO_D13_INDEPENDENT_XML_RESULTS.json]
set -e
cd "$(dirname "$0")"
if [ ! -x venv/bin/python ]; then
  python3 -m venv venv
  venv/bin/pip install -q -r requirements.txt
fi
exec venv/bin/python tests/reconstruct_records.py "$@"
