#!/usr/bin/env bash
# Builds and tests the workspace. ROS 2 has to be switched on in this terminal.
set -eo pipefail
cd "$(dirname "$0")/.."
echo "ROS: ${ROS_DISTRO:?not switched on in this terminal}   $(uname -sm)   $(python3 --version)"
ros2 pkg executables demo_nodes_cpp 2>/dev/null | grep talker || echo "(no demo nodes: fine with ros-base)"
if command -v apt-get >/dev/null && [ -z "${CONDA_PREFIX:-}" ]; then
  [ -e /etc/ros/rosdep/sources.list.d/20-default.list ] || sudo rosdep init
  rosdep update
  rosdep install --from-paths src --ignore-src -y
fi
colcon build --symlink-install
colcon test
colcon test-result --verbose
