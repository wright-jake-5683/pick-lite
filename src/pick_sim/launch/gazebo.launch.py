"""The table and the arm in Gazebo, connected to the topics of pick-lite."""

import platform

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

MAC = platform.system() == 'Darwin'  # there the window is a program of its own: gz sim -g
CLOCK = {'use_sim_time': True}


def generate_launch_description():
    file = PathJoinSubstitution([FindPackageShare('pick_description'), 'urdf', 'arm.urdf.xacro'])
    world = PathJoinSubstitution([FindPackageShare('pick_sim'), 'worlds', 'table.sdf'])
    description = ParameterValue(Command(['xacro ', file, ' sim:=true']), value_type=str)
    start_gazebo = PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])

    def gazebo(options, condition):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(start_gazebo),
            launch_arguments={'gz_args': [options, world], 'on_exit_shutdown': 'true'}.items(),
            condition=condition,
        )

    window = LaunchConfiguration('window')
    return LaunchDescription(
        [
            DeclareLaunchArgument('window', default_value='true', description='false: without the 3D window'),
            # Gazebo's programs find each other over the network. Macs often block that, but not to themselves
            *([SetEnvironmentVariable('GZ_IP', '127.0.0.1')] if MAC else []),
            gazebo('-r -s ' if MAC else '-r ', IfCondition(window)),
            gazebo('-r -s ' if MAC else '-r -s --headless-rendering ', UnlessCondition(window)),
            Node(
                package='robot_state_publisher',
                executable='robot_state_publisher',
                parameters=[{'robot_description': description}, CLOCK],
            ),
            Node(package='ros_gz_sim', executable='create', arguments=['-topic', 'robot_description', '-name', 'arm']),
            Node(
                package='ros_gz_bridge',
                executable='parameter_bridge',
                arguments=[
                    '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                    '/wrist/image@sensor_msgs/msg/Image[gz.msgs.Image',
                ],
                output='screen',
            ),
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['joint_state_broadcaster', 'motors', '--controller-manager-timeout', '60'],
            ),
            Node(package='pick_sim', executable='gazebo_driver', parameters=[CLOCK], output='screen'),
        ]
    )
