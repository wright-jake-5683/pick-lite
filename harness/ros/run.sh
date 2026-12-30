#!/usr/bin/env bash
# Runs a file from this folder with ROS's Python, plus the package mcp: ros/run.sh server.py
# Fetches ROS by itself, so it can be started from a terminal that knows nothing about ROS.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
python=python3
if [ -f /opt/ros/jazzy/setup.bash ]; then
  source /opt/ros/jazzy/setup.bash
  python=/usr/bin/python3 # the one that Ubuntu's ROS was built for
elif [ -z "$ROS_DISTRO" ]; then # Mac: ROS lives in the Pixi environment
  exec pixi run -q --manifest-path "$root/pixi.toml" "$here/run.sh" "$@"
fi
source "$root/install/setup.bash"
if [ ! -x "$here/.venv/bin/python" ]; then
  uv venv -q --system-site-packages --python "$(command -v $python)" "$here/.venv" >&2
  uv pip install -q --python "$here/.venv/bin/python" 'mcp>=2.4' >&2
fi
exec "$here/.venv/bin/python" "$here/$1" "${@:2}"
