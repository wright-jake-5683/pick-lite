# The commands of this project. `just` alone lists them.
set shell := ["bash", "-c"]

switch_on := "source install/setup.bash"

# list the commands
default:
    @just --list

# build everything, or only the packages named
build *packages:
    colcon build {{ if packages == "" { "" } else { "--packages-up-to " + packages } }}

# run all the tests
test: build
    colcon test
    colcon test-result --verbose

# start pick-lite, e.g. just run robot:=yam-03
run *arguments: build
    {{ switch_on }} && ros2 launch bringup pick.launch.py {{ arguments }}

# sort the parts in MuJoCo
sort: build
    {{ switch_on }} && ros2 launch bringup sort.launch.py window:=true

# enable the arm
enable:
    {{ switch_on }} && ros2 service call /arm/enable std_srvs/srv/SetBool "{data: true}"

# formatting, types, secrets: the same as before each commit
check:
    pre-commit run --all-files

# delete what the build made
clean:
    rm -rf build install log
