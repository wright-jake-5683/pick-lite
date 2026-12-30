#!/usr/bin/env bash
# A walled-in place for programs that somebody else has written, for example a model.
# The program comes in through standard input: ./sandbox.sh < program.py
set -e
here="$(cd "$(dirname "$0")" && pwd)"
exec docker run --rm -i \
  --network none \
  --read-only \
  --cap-drop ALL \
  --memory 1g --pids-limit 100 \
  -v "$here/cases:/cases:ro" \
  python:3.12-slim python -
