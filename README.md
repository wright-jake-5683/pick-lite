# pick-lite

A small robot application on ROS 2 Jazzy: a pretend camera, a detector, a rule that chooses a part, and a pretend arm.
It belongs to the "Develop, Debug & Deploy" path, and it's the little sister of `pick-and-patrol`.

| | Ubuntu 24.04, or WSL2 on Windows | Mac with an Apple chip |
|---|---|---|
| once | `./setup/ubuntu.sh` | install [Pixi](https://pixi.sh) |
| in each terminal | `source /opt/ros/jazzy/setup.bash` | `pixi shell` |
| build and test | `./setup/check.sh` | `./setup/check.sh` |

    source install/setup.bash        # setup.zsh on a Mac
    ros2 launch bringup pick.launch.py
    ros2 service call /arm/enable std_srvs/srv/SetBool "{data: true}"
