"""Sorts the parts into the tray, in MuJoCo: ros2 launch bringup sort.launch.py [robot:=mujoco] [window:=true]"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    settings = PathJoinSubstitution([FindPackageShare('bringup'), 'config', [LaunchConfiguration('robot'), '.yaml']])

    def node(package, executable, **more):
        return Node(package=package, executable=executable, parameters=[settings], output='screen', **more)

    return LaunchDescription(
        [
            DeclareLaunchArgument('robot', default_value='mujoco', description='which file in config/ to use'),
            DeclareLaunchArgument('window', default_value='false', description="true: show the camera's picture"),
            node('pick_sim', 'mujoco'),
            node('part_detector', 'detector'),
            node('pick_policy', 'sorter'),
            Node(
                package='rqt_image_view',
                executable='rqt_image_view',
                arguments=['/wrist/image'],
                condition=IfCondition(LaunchConfiguration('window')),
            ),
        ]
    )
