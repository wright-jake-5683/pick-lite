"""Shows the arm with sliders for its joints: ros2 launch pick_description view.launch.py"""

from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    file = PathJoinSubstitution([FindPackageShare('pick_description'), 'urdf', 'arm.urdf.xacro'])
    description = ParameterValue(Command(['xacro ', file]), value_type=str)
    return LaunchDescription(
        [
            Node(
                package='robot_state_publisher',
                executable='robot_state_publisher',
                parameters=[{'robot_description': description}],
            ),
            Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui'),
            Node(package='rviz2', executable='rviz2'),
        ]
    )
