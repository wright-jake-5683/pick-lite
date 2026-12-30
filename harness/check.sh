#!/usr/bin/env bash
# Tests the harness without a model: the loop, the server in ROS's Python, the recordings, and the yardstick.
# Needs a finished build of the workspace (../setup/check.sh) and uv.
set -eo pipefail
cd "$(dirname "$0")"
uv sync --locked
uv run pytest -q
./ros/run.sh cases.py
uv run inspect eval evals.py --model none -T helper=rule --display plain | grep -E '^(all|arm|camera|healthy|late|too|wrong)'
if [ "$1" = sandbox ]; then ./sandbox.sh < tests/tries_to_get_out.py; fi
