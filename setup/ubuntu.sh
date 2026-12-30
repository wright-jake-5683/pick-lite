#!/usr/bin/env bash
# ROS 2 Jazzy on Ubuntu 24.04, also inside WSL2: the steps from https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html
set -euo pipefail
[ "$(. /etc/os-release && echo "$VERSION_ID")" = 24.04 ] || { echo "This needs Ubuntu 24.04."; exit 1; }

sudo apt-get update
sudo apt-get install -y locales software-properties-common curl
sudo locale-gen en_US.UTF-8
sudo add-apt-repository -y universe

# where ROS 2 packages come from, and the key that signs them
version=$(curl -fsSL -o /dev/null -w '%{url_effective}' https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')
curl -fL -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${version}/ros2-apt-source_${version}.noble_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb

sudo apt-get update
sudo apt-get install -y "ros-jazzy-${1:-desktop}" ros-dev-tools
echo "Done. In each new terminal: source /opt/ros/jazzy/setup.bash"
