#!/usr/bin/env bash
# MuJoCo and Gazebo on Ubuntu 24.04, also inside WSL2. On a Mac: pixi run -e sim ...
set -eo pipefail
cd "$(dirname "$0")/.."
sudo apt-get install -y ros-jazzy-ros-gz ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-xacro ros-jazzy-robot-state-publisher python3-venv libegl1 libgl1

# MuJoCo isn't in apt. It gets an environment of its own that can still see ROS.
python3 -m venv --system-site-packages .venv
touch .venv/COLCON_IGNORE    # or else colcon looks for packages in there
.venv/bin/pip install 'mujoco>=3.3' 'numpy<2'    # cv_bridge was built for numpy 1

source /opt/ros/jazzy/setup.bash
.venv/bin/python -m colcon build --packages-select pick_sim    # so that its programs start with this Python
.venv/bin/python -c "import mujoco, rclpy; print('MuJoCo', mujoco.__version__, 'and ROS in one Python')"
