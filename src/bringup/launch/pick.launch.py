"""Starts all of pick-lite: ros2 launch bringup pick.launch.py [robot:=yam-03] [camera:=false] [world:=gazebo]"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EqualsSubstitution, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot, world, camera = (LaunchConfiguration(name) for name in ('robot', 'world', 'camera'))
    model = {'model': LaunchConfiguration('model')}
    settings = PathJoinSubstitution([FindPackageShare('bringup'), 'config', [robot, '.yaml']])
    gazebo = PathJoinSubstitution([FindPackageShare('pick_sim'), 'launch', 'gazebo.launch.py'])

    def node(package, executable, *more_settings, **more):
        settings_all = [settings, *more_settings]
        return Node(package=package, executable=executable, parameters=settings_all, output='screen', **more)

    return LaunchDescription(
        [
            DeclareLaunchArgument('robot', default_value='pretend', description='which file in config/ to use'),
            DeclareLaunchArgument('world', default_value='none', description='gazebo: camera and arm from there'),
            DeclareLaunchArgument(
                'camera',
                default_value=EqualsSubstitution(world, 'none'),
                description='false when a bag or a real camera is used',
            ),
            node('wrist_camera', 'camera', condition=IfCondition(camera)),
            DeclareLaunchArgument('model', default_value='', description='ONNX file for the detector; empty: the rule'),
            node('part_detector', 'detector', model),
            node('pick_policy', 'policy'),
            node('arm_driver', 'driver', condition=IfCondition(EqualsSubstitution(world, 'none'))),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(gazebo), condition=IfCondition(EqualsSubstitution(world, 'gazebo'))
            ),
        ]
    )
