"""Publishes a picture of the pretend table on /wrist/image."""
import numpy as np
import rclpy
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

from wrist_camera import scene


class Camera(Node):
    def __init__(self):
        super().__init__('wrist_camera')
        rate = self.declare_parameter('rate', 10.0).value
        self.rng = np.random.default_rng(self.declare_parameter('seed', 1).value)
        self.parts = scene.new_parts(self.rng)
        self.bridge = CvBridge()
        self.pub = self.create_publisher(Image, 'wrist/image', qos_profile_sensor_data)
        self.create_timer(1.0 / rate, self.take_picture)
        self.get_logger().info(f'{len(self.parts)} parts on the table, {rate:g} pictures per second')

    def take_picture(self):
        msg = self.bridge.cv2_to_imgmsg(scene.draw(self.parts, self.rng), 'bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'wrist_camera'
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = Camera()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        if rclpy.ok():    # while ROS shuts down, a last message may fail; that's no fault
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
