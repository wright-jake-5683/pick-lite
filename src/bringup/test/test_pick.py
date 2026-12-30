"""Starts everything and waits until the gripper stands above a part."""

import math
import time
import unittest

import launch
import launch_testing.actions
import launch_testing.asserts
import rclpy
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from std_srvs.srv import SetBool


def generate_test_description():
    start = get_package_share_directory('bringup') + '/launch/pick.launch.py'
    return launch.LaunchDescription(
        [
            SetEnvironmentVariable('ROS_AUTOMATIC_DISCOVERY_RANGE', 'LOCALHOST'),
            IncludeLaunchDescription(PythonLaunchDescriptionSource(start)),
            launch_testing.actions.ReadyToTest(),
        ]
    )


class TestPick(unittest.TestCase):
    def setUp(self):
        rclpy.init()
        self.node = rclpy.create_node('test_pick')

    def tearDown(self):
        self.node.destroy_node()
        rclpy.shutdown()

    def wait_until(self, condition, limit, what):
        end = time.monotonic() + limit
        while not condition():
            self.assertLess(time.monotonic(), end, f'waited {limit} s for {what}')
            rclpy.spin_once(self.node, timeout_sec=0.05)

    def test_gripper_reaches_a_part(self):
        seen = {}
        self.node.create_subscription(PoseStamped, 'arm/command', lambda m: seen.update(goal=m.pose.position), 10)
        self.node.create_subscription(PoseStamped, 'arm/pose', lambda m: seen.update(at=m.pose.position), 10)
        self.wait_until(lambda: len(seen) == 2, 20, 'a command and a pose')

        enable = self.node.create_client(SetBool, 'arm/enable')
        self.assertTrue(enable.wait_for_service(10))
        answer = enable.call_async(SetBool.Request(data=True))
        self.wait_until(answer.done, 5, 'the answer of /arm/enable')

        def arrived():
            a, b = seen['at'], seen['goal']
            return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z)) < 0.003

        self.wait_until(arrived, 15, 'the gripper to arrive')


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(proc_info)
