"""Starts all of pick-lite: ros2 launch bringup pick.launch.py [robot:=yam-03] [camera:=false]"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot = LaunchConfiguration('robot')
    settings = PathJoinSubstitution([FindPackageShare('bringup'), 'config', [robot, '.yaml']])

    def node(package, executable, **more):
        return Node(package=package, executable=executable, parameters=[settings], output='screen', **more)

    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='pretend', description='which file in config/ to use'),
        DeclareLaunchArgument('camera', default_value='true', description='false when a bag or a real camera supplies the pictures'),
        node('wrist_camera', 'camera', condition=IfCondition(LaunchConfiguration('camera'))),
        node('part_detector', 'detector'),
        node('pick_policy', 'policy'),
        node('arm_driver', 'driver'),
    ])
