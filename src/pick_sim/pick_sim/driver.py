"""What both simulated arms have in common: the same topics, service and limits as the driver in C++."""

import rclpy
from geometry_msgs.msg import PoseStamped
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import SetBool

from pick_sim.kinematics import reachable, step_toward, to_joints, to_point

RATE = 50  # steps per second
START = (0.30, 0.0, 0.30)


class SimDriver(Node):
    """Follows /arm/command at a limited speed. How the joints move is up to the simulator."""

    def __init__(self, name):
        super().__init__(name)
        speed = ParameterDescriptor(
            description='speed of the gripper in meters per second',
            floating_point_range=[FloatingPointRange(from_value=0.01, to_value=0.25)],
        )
        self.declare_parameter('max_speed', 0.10, speed)
        self.enabled, self.at, self.goal = False, START, START
        self.pub = self.create_publisher(PoseStamped, 'arm/pose', 10)
        self.create_subscription(PoseStamped, 'arm/command', self.on_command, 10)
        self.create_service(SetBool, 'arm/enable', self.on_enable)
        self.create_timer(1 / RATE, self.move)

    def send_joints(self, angles):
        raise NotImplementedError

    def read_joints(self):
        """The measured angles, or None as long as there are none."""
        raise NotImplementedError

    def on_command(self, msg):
        goal = msg.pose.position.x, msg.pose.position.y, msg.pose.position.z
        if not self.enabled:
            return
        if not reachable(*goal):
            self.get_logger().warning('refused: ({:.2f}, {:.2f}, {:.2f})'.format(*goal), throttle_duration_sec=2.0)
            return
        self.goal = goal

    def on_enable(self, request, response):
        self.enabled = request.data
        if not self.enabled:
            self.goal = self.at
        response.success, response.message = (True, 'arm enabled' if self.enabled else 'arm stopped')
        self.get_logger().info(response.message)
        return response

    def move(self):
        self.at = step_toward(self.at, self.goal, self.get_parameter('max_speed').value / RATE)
        self.send_joints(to_joints(*self.at))
        angles = self.read_joints()
        if angles is None:
            return
        out = PoseStamped()
        out.header.stamp, out.header.frame_id = self.get_clock().now().to_msg(), 'base'
        out.pose.position.x, out.pose.position.y, out.pose.position.z = map(float, to_point(*angles))
        out.pose.orientation.x, out.pose.orientation.w = 1.0, 0.0
        self.pub.publish(out)


def run(make_node):
    rclpy.init()
    node = make_node()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        if rclpy.ok():  # while ROS shuts down, a last message may fail; that's no fault
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
