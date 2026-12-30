"""Listens to /parts and publishes the next target for the gripper on /arm/command."""

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time

from pick_interfaces.msg import Parts
from pick_policy.choose import Patience


class Policy(Node):
    def __init__(self):
        super().__init__('pick_policy')
        self.declare_parameter('min_score', 0.7)
        self.patience = Patience(self.declare_parameter('patience', 5.0).value)  # seconds
        self.pub = self.create_publisher(PoseStamped, 'arm/command', 10)
        self.create_subscription(Parts, 'parts', self.on_parts, 10)

    def on_parts(self, msg):
        now = Time.from_msg(msg.header.stamp).nanoseconds / 1e9
        parts = [(p.x, p.y, p.score) for p in msg.parts]
        target = self.patience.choose(parts, now, self.get_parameter('min_score').value)
        if target is None:
            self.get_logger().warning('nothing to pick', throttle_duration_sec=5.0)
            return
        out = PoseStamped(header=msg.header)
        out.pose.position.x, out.pose.position.y, out.pose.position.z = (target[0], target[1], 0.05)
        out.pose.orientation.x, out.pose.orientation.w = 1.0, 0.0  # gripper points down
        self.pub.publish(out)


def main():
    rclpy.init()
    node = Policy()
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


if __name__ == '__main__':
    main()
