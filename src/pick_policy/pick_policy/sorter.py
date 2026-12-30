"""Sorts all the parts it sees into the tray. Needs an arm with a suction cup: /gripper/suction."""

from math import dist

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from std_srvs.srv import SetBool

from pick_interfaces.msg import Parts
from pick_policy.choose import choose
from pick_policy.sort import HOME, on_table, steps


class Sorter(Node):
    def __init__(self):
        super().__init__('sorter')
        self.declare_parameter('min_score', 0.7)
        self.pub = self.create_publisher(PoseStamped, 'arm/command', 10)
        self.create_subscription(PoseStamped, 'arm/pose', self.on_pose, 10)
        self.create_subscription(Parts, 'parts', self.on_parts, 10)
        self.suction = self.create_client(SetBool, 'gripper/suction')
        self.todo, self.finished = [(HOME, False)], False
        self.at, self.look_from, self.holding, self.ready_at = None, None, False, None
        self.create_timer(0.1, self.tick)

    def on_pose(self, msg):
        self.at = msg.pose.position.x, msg.pose.position.y, msg.pose.position.z

    def on_parts(self, msg):
        """Decides only on a picture that was taken after the arm had moved out of the way."""
        if self.todo or self.look_from is None or Time.from_msg(msg.header.stamp) < self.look_from:
            return
        parts = [(p.x, p.y, p.score) for p in msg.parts]
        waiting = on_table(parts)
        in_tray = len(parts) - len(waiting)  # counted in the picture, not in our head
        part = choose(waiting, self.get_parameter('min_score').value)
        if part is None:
            if not self.finished:
                self.get_logger().info(f'table is empty, {in_tray} parts in the tray')
            self.finished = True
            return
        self.finished = False
        self.todo = steps(part, in_tray)
        self.get_logger().info(f'next: the part at ({part[0]:.3f}, {part[1]:.3f}), {in_tray} in the tray')

    def tick(self):
        if not self.todo or self.at is None:
            return
        goal, hold = self.todo[0]
        out = PoseStamped()
        out.header.stamp, out.header.frame_id = self.get_clock().now().to_msg(), 'base'
        out.pose.position.x, out.pose.position.y, out.pose.position.z = goal
        out.pose.orientation.x, out.pose.orientation.w = 1.0, 0.0
        self.pub.publish(out)
        now = self.get_clock().now()
        if dist(self.at, goal) > 0.004:
            return
        if hold != self.holding:
            if not self.suction.service_is_ready():
                self.get_logger().warning('waiting for /gripper/suction', throttle_duration_sec=5.0)
                return
            self.suction.call_async(SetBool.Request(data=hold))
            self.holding, self.ready_at = (hold, now.nanoseconds + 400_000_000)  # give the cup a moment
        if self.ready_at and now.nanoseconds < self.ready_at:
            return
        self.todo.pop(0)
        self.look_from = now


def main():
    rclpy.init()
    node = Sorter()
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
