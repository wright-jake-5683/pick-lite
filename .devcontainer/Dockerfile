# Everything pick-lite needs, on Ubuntu 24.04. Exists for Intel, AMD and ARM, so also for a Mac with an Apple chip.
FROM ros:jazzy-ros-base-noble

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash-completion clang-format gdb git less nano python3-venv ros-dev-tools \
      ros-jazzy-rviz2 ros-jazzy-rqt-image-view ros-jazzy-joint-state-publisher-gui \
    && rm -rf /var/lib/apt/lists/*

# The user "ubuntu" (number 1000) comes with the image. It may install packages, but nothing belongs to root by accident.
RUN echo 'ubuntu ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ubuntu
RUN echo 'source /opt/ros/jazzy/setup.bash; [ -f install/setup.bash ] && source install/setup.bash' >> /home/ubuntu/.bashrc
